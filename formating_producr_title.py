import re


STOP_WORDS = {
    "for", "fits", "fit", "replaces", "replacement", "with", "part",
    "number", "no", "compatible", "the", "ge", "general", "electric"
}

def clean_title_for_amazon(title: str) -> str:
    t = title.lower()
    t = re.sub(r"[a-z]{2,}[0-9]{2,}", " ", t)
    t = re.sub(r"(fits:|for:|replaces:)", " ", t)
    t = re.sub(r"[^a-z\s]", " ", t)
    tokens = t.split()
    tokens = [word for word in tokens if word not in STOP_WORDS and len(word) > 2]
    if len(tokens) > 4:
        tokens = tokens[:4]
    cleaned = " ".join(tokens).strip()

    return cleaned
