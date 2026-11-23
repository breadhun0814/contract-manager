import os
from functools import lru_cache

MODEL_ID = "HuggingFaceTB/SmolLM2-135M-Instruct"

@lru_cache(maxsize=2)
def load_model(model_path, adapter=None):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(model_path, local_files_only=True)
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter, local_files_only=True)
    return tokenizer, model.eval()

def dialogue(tokenizer, prompt):
    return tokenizer.apply_chat_template([{"role": "user", "content": prompt}],
                                         tokenize=False, add_generation_prompt=True)

class LocalModel:
    def __init__(self, path, adapter=None):
        self.path = path
        self.adapter = adapter
        self.name = os.path.basename(os.path.normpath(path))

    def generate(self, prompt):
        import torch
        tokenizer, model = load_model(self.path, self.adapter)
        inputs = tokenizer(dialogue(tokenizer, prompt), return_tensors="pt", add_special_tokens=False)
        if inputs.input_ids.shape[1] > 7000:
            raise ValueError("모델 입력 길이 제한을 넘었습니다.")
        with torch.inference_mode():
            output = model.generate(**inputs, max_new_tokens=192, do_sample=False,
                                    pad_token_id=tokenizer.eos_token_id)
        return tokenizer.decode(output[0, inputs.input_ids.shape[1]:], skip_special_tokens=True)

    def embed(self, texts):
        import torch
        import torch.nn.functional as functional
        tokenizer, model = load_model(self.path)
        base = model.base_model
        vectors = []
        with torch.inference_mode():
            for text in texts:
                inputs = tokenizer(text, return_tensors="pt", max_length=384, truncation=True)
                hidden = base(**inputs).last_hidden_state.mean(dim=1)
                vectors.append(functional.normalize(hidden, dim=-1)[0].tolist())
        return vectors

