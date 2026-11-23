"""Find review candidates from explicit article references within one version."""
import re
from collections import defaultdict


QUALIFIER_MARKER = re.compile(
    r"다만|예외|제외한다|경우에?만|경우에는|(?:완료|확인|접수|성립)되면|(?:한|된|있을|없을)\s+때(?:에만|에는)"
    r"|에도\s*불구하고|에\s*한하여|에만\s*적용"
)
ARTICLE = r"제\s*(\d{1,4})\s*조(?:\s*의\s*(\d{1,3}))?"
HEADING = re.compile(r"^\s*" + ARTICLE + r"(?=\s|[(:：.（]|$)")
MENTION = re.compile(ARTICLE + r"(?!\s*의\s*\d)")
HEADING_TITLE = re.compile(r"^\s*[（(]([^()（）\n]{2,70})[）)]")
PLAIN_TITLE = re.compile(r"^\s*[:：.]?\s*([^,.;!?。！？\n]{2,40})\s*$")
STANDALONE_TITLE = re.compile(r"^\s*[【〔]([^】〕\n]{2,70})[】〕]\s*$")
TITLE_MENTION = re.compile(
    r"""[‘“「『"']([^’”」』"'\r\n]{2,70})[’”」』"']\s*(?:조항\s*)?"""
    r"(?:에\s*(?:따라|따르|따른|의하|의한|해당|정한)|에서\s*(?:정|규정)|에도\s*불구하고|[을를]\s*(?:따르|따른|적용|참조))"
)


def title_key(title):
    return " ".join(title.split())


def article_label(key):
    number, subnumber = key
    return f"제{number}조" + (f"의{subnumber}" if subnumber else "")


class ClauseLinks:
    def __init__(self, blocks):
        ordered = sorted(blocks, key=lambda block: (
            block["page"] or 0,
            block["box"][1] if block["box"] else float("inf"),
            block["id"],
        ))
        self.blocks = {block["id"]: block for block in ordered}
        self.sections = {}
        self.by_section = defaultdict(list)
        self.incoming = defaultdict(list)
        self.mentions = {}
        self.labels = {}
        current = None
        counts = defaultdict(int)
        titles = defaultdict(list)
        named_mentions = {}
        for block in ordered:
            identifier = block["id"]
            body = block["text"]
            heading = HEADING.match(body)
            if heading:
                current = heading.groups()
                counts[current] += 1
                self.labels[current] = article_label(current)
                body = body[heading.end():]
                if title := HEADING_TITLE.match(body):
                    titles[title_key(title[1])].append(current)
                    body = body[title.end():]
                elif (title := PLAIN_TITLE.fullmatch(body)) and 2 <= len(title[1].split()) <= 5:
                    label = title_key(title[1])
                    if not label.endswith(("한다", "된다", "있다", "없다", "이다", "따른다")):
                        titles[label].append(current)
            elif title := STANDALONE_TITLE.fullmatch(body):
                label = title_key(title[1])
                current = (label, "title")
                counts[current] += 1
                titles[label].append(current)
                self.labels[current] = f"「{label}」"
                body = ""
            self.sections[identifier] = current
            self.mentions[identifier] = {match.groups() for match in MENTION.finditer(body)}
            named_mentions[identifier] = {title_key(match[1]) for match in TITLE_MENTION.finditer(body)}
            if QUALIFIER_MARKER.search(block["text"]):
                self.by_section[current].append(identifier)
        self.known = {key for key, count in counts.items() if count == 1}
        unique_titles = {label: sections[0] for label, sections in titles.items()
                         if len(sections) == 1 and sections[0] in self.known}
        ambiguous_titles = {label for label, sections in titles.items()
                            if label not in unique_titles and any(self.by_section[key] for key in sections)}
        self.ambiguous = {identifier: names & ambiguous_titles for identifier, names in named_mentions.items()}
        for identifier, names in named_mentions.items():
            self.mentions[identifier].update(unique_titles[name] for name in names if name in unique_titles)
            if QUALIFIER_MARKER.search(self.blocks[identifier]["text"]):
                for key in self.mentions[identifier]:
                    self.incoming[key].append(identifier)

    def ambiguous_titles(self, references):
        return sorted({name for ref in references for name in self.ambiguous.get(ref["id"], ())})[:6]

    def candidates(self, references):
        included = {ref["id"] for ref in references}
        suggestions = {}
        for identifier in sorted(included):
            source = self.sections.get(identifier)
            for target in sorted(self.mentions.get(identifier, set()) & self.known, key=self.labels.__getitem__):
                if target != source:
                    for related in self.by_section[target]:
                        suggestions.setdefault(related, f"문단 {identifier}에서 {self.labels[target]} 참조")
            if source in self.known:
                for related in self.incoming[source]:
                    if self.sections[related] != source:
                        suggestions.setdefault(related, f"{self.labels[source]} 참조 · 조건·예외 표현")
        return [{"id": identifier, "page": block["page"],
                 "reason": suggestions[identifier]}
                for identifier, block in self.blocks.items() if identifier in suggestions and identifier not in included][:12]
