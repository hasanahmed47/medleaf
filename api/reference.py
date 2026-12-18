import re

BRACKET = re.compile(r"\[([^\[\]]+)\]")


def normalize(text):
    return re.sub(r"[\s_]+", " ", text.strip().lower())


def cited_pairs(answer):
    pairs = set()
    for content in BRACKET.findall(answer):
        for part in content.split(";"):
            if " - " not in part:
                continue
            medicine, section = part.split(" - ", 1)
            pairs.add((normalize(medicine), normalize(section)))
    return pairs


def verify_sources(answer, chunks):
    pairs = cited_pairs(answer)
    used = []
    for chunk in chunks:
        key = (normalize(chunk["medicine"]), normalize(chunk["section"]))
        if key in pairs:
            used.append(chunk)
    return used