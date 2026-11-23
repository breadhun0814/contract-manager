import argparse
from collections import Counter
import json
from pathlib import Path
import platform
import random
import statistics
from time import perf_counter

from deadlines import calculate
from documents import citations
from ml_data import splits
from modeling import LocalModel, dialogue, load_model
from prompts import FIELDS, PROMPT_VERSION, extraction_prompt, parse_json

def save(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def train(args, rows):
    import torch
    from peft import LoraConfig, TaskType, get_peft_model
    from transformers import set_seed
    set_seed(23)
    device = "cuda" if torch.cuda.is_available() and not args.cpu else "cpu"
    tokenizer, base = load_model(args.model)
    model = get_peft_model(base, LoraConfig(task_type=TaskType.CAUSAL_LM, r=8,
        lora_alpha=16, target_modules=["q_proj","v_proj"], lora_dropout=.05)).to(device)
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=3e-4)

    def loss(row):
        prompt = dialogue(tokenizer, extraction_prompt(row["blocks"]))
        response = json.dumps({"obligations":row["gold"]}, ensure_ascii=False) + tokenizer.eos_token
        head = tokenizer.encode(prompt, add_special_tokens=False)
        tail = tokenizer.encode(response, add_special_tokens=False)
        inputs = torch.tensor([head + tail], device=device)
        labels = torch.tensor([[-100] * len(head) + tail], device=device)
        return model(input_ids=inputs, attention_mask=torch.ones_like(inputs), labels=labels).loss

    started = perf_counter()
    losses = []
    model.train()
    order = list(rows["train"])
    random.Random(23).shuffle(order)
    for step in range(args.steps):
        optimizer.zero_grad()
        value = loss(order[step % len(order)])
        if not torch.isfinite(value):
            raise RuntimeError("학습 손실이 유한하지 않습니다.")
        value.backward()
        optimizer.step()
        losses.append(round(value.item(), 6))
        print(f"step {step + 1}/{args.steps}: loss {value.item():.4f}", flush=True)
    model.eval()
    with torch.inference_mode():
        valid_loss = statistics.mean(loss(row).item() for row in rows["validation"])
    model.save_pretrained(args.adapter)
    save(args.output, {"model":args.model, "adapter":args.adapter, "seed":23, "device":device,
         "python":platform.python_version(), "torch":torch.__version__, "steps":args.steps,
         "train_rows":len(order), "validation_rows":len(rows["validation"]),
         "learning_rate":.0003, "rank":8, "loss":losses,
         "validation_loss":round(valid_loss, 6), "seconds":round(perf_counter()-started,3)})

def extraction(model, examples):
    totals = {key: [0,0,0] for key in (*FIELDS,"obligation","evidence","defer")}
    failures, latency = [], []
    def normalized(value):
        return " ".join(str(value).split())
    def values(items, key):
        if key == "obligation":
            return Counter((normalized(item.get("party","")), normalized(item.get("action",""))) for item in items)
        if key == "evidence":
            return Counter((r["id"], r["quote"]) for item in items for r in item.get("refs", []))
        return Counter(normalized(item.get(key,"")) for item in items if normalized(item.get(key,"")))
    for row in examples:
        started = perf_counter()
        parsed = True
        try:
            actual = parse_json(model.generate(extraction_prompt(row["blocks"])))["obligations"]
            if not isinstance(actual, list):
                raise ValueError("invalid schema")
            for item in actual:
                if not isinstance(item, dict) or not isinstance(item.get("action"), str) or not item["action"].strip():
                    raise ValueError("invalid schema")
                for key in FIELDS:
                    if key in item and not isinstance(item[key], str):
                        raise ValueError("invalid field")
                citations([dict(block, page=None, box=None) for block in row["blocks"]], item["refs"])
        except (ValueError, KeyError, TypeError):
            actual, parsed = [], False
        latency.append(perf_counter()-started)
        for key, counts in totals.items():
            if key == "defer":
                # Valid extraction with missing actor or open-ended expression requires review.
                uncertain = parsed and any(not item.get("party") or not item.get("deadline_text")
                    or any(word in item.get("deadline_text","") for word in ("협의","즉시","달력일","합리적"))
                    for item in actual)
                expected, observed = Counter([True] if row["defer"] else []), Counter([True] if uncertain else [])
            else:
                expected, observed = values(row["gold"], key), values(actual, key)
            counts[0] += sum((expected & observed).values())
            counts[1] += sum((observed - expected).values())
            counts[2] += sum((expected - observed).values())
        if not parsed or actual != row["gold"]:
            failures.append({"contract":row["contract"],"kind":"mismatch" if parsed else "invalid JSON/schema/evidence",
                             "expected":row["gold"],"actual":actual})
    def metric(tp, fp, fn):
        return {"tp":tp,"fp":fp,"fn":fn,"precision":tp/(tp+fp) if tp+fp else None,
                "recall":tp/(tp+fn) if tp+fn else None,"f1":2*tp/(2*tp+fp+fn) if tp+fp+fn else None}
    return {"metrics": {key:metric(*counts) for key, counts in totals.items()},
            "median_seconds":round(statistics.median(latency),3), "failures":failures}

def rag(model, embedder, examples, use_rag):
    from ai_routes import index, search
    from contextlib import closing
    from qdrant_client import QdrantClient
    results = []
    for i,row in enumerate(examples, 1):
        target = row["blocks"][0]
        others = [r["blocks"][0] for r in examples if r is not row]
        blocks = [dict(b,id=j,page=1) for j,b in enumerate([*others,target], 1)]
        text = row["gold"][0]["action"] + "의 기한 표현은?" if row["gold"] else "정해진 의무 기한이 있는가?"
        expected_quote = row["gold"][0]["deadline_text"] if row["gold"] else ""
        expected_ids = [len(blocks)] if expected_quote else []
        started = perf_counter()
        if use_rag:
            with closing(QdrantClient(":memory:")) as client:
                version = {"id":i,"contract_id":i}
                index(client,"clauses",version,blocks,embedder)
                context = search(client,"clauses",version,blocks,text,embedder)
        else:
            context = []
        try:
            response = parse_json(model.generate(
                '문단에서 기한 원문을 찾아 JSON {"quote":"","citations":[]}로 답한다. '
                '근거가 없으면 빈 인용과 빈 배열을 반환한다.\n' +
                json.dumps({"question":text,"evidence":context},ensure_ascii=False)))
            ids, quote = response.get("citations"), response.get("quote")
            valid = isinstance(ids,list) and isinstance(quote,str) and all(
                type(value) is int and value in {b["id"] for b in context} for value in ids)
        except (ValueError, TypeError):
            valid, ids, quote = False, None, None
        results.append({"contract":row["contract"],"valid":valid,
            "quote_correct":valid and quote==expected_quote,"citations_correct":valid and ids==expected_ids,
            "retrieved_ids":[b["id"] for b in context],"expected_ids":expected_ids,
            "expected_quote":expected_quote,"response_quote":quote,"response_citations":ids,
            "seconds":round(perf_counter()-started,3)})
    return {"n":len(results),"answer_accuracy":sum(r["quote_correct"] for r in results)/len(results),
            "citation_accuracy":sum(r["citations_correct"] for r in results)/len(results),
            "median_seconds":statistics.median(r["seconds"] for r in results),"cases":results}

def evaluate(args, rows):
    import torch
    base = LocalModel(args.model)
    adapted = LocalModel(args.model, args.adapter)
    test = rows["test"]
    calendar = {"weekend":[5,6],"holidays":[]}
    dates = [calculate(row["rule"], {}, calendar)[0] == row["due"] for row in test]
    report = {"synthetic":True,"splits":{key:len(value) for key,value in rows.items()},
        "model":args.model,"adapter":args.adapter,"prompt":PROMPT_VERSION,"device":"cpu",
        "platform":platform.platform(),"python":platform.python_version(),"torch":torch.__version__,
        "deadline_gold_rule_accuracy":sum(dates)/len(dates),
        "extraction":{"base":extraction(base,test),"lora":extraction(adapted,test)},
        "rag":{"base_only":rag(base,base,test,False),"base_rag":rag(base,base,test,True),
               "lora_rag":rag(adapted,base,test,True)}}
    save(args.output, report)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=["validate","train","evaluate","infer"])
    parser.add_argument("--model")
    parser.add_argument("--adapter")
    parser.add_argument("--steps", type=int, default=12)
    parser.add_argument("--cpu", action="store_true")
    parser.add_argument("--output", default="runs/report.json")
    parser.add_argument("--clause")
    args = parser.parse_args()
    rows = splits()
    if args.task == "validate":
        print({key:len(value) for key,value in rows.items()})
        return
    if not args.model:
        parser.error("--model is required")
    import torch
    torch.set_num_threads(4)
    if args.task == "infer":
        if not args.clause:
            parser.error("--clause is required")
        print(LocalModel(args.model,args.adapter).generate(extraction_prompt([{"id":1,"text":args.clause}])))
    elif not args.adapter or args.steps < 1:
        parser.error("--adapter and positive --steps are required")
    elif args.task == "train":
        train(args, rows)
    else:
        evaluate(args, rows)

if __name__ == "__main__":
    main()

