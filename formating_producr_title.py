import re


STOP_WORDS = {
    "for", "fits", "fit", "replaces", "replacement", "with", "part",
    "number", "no", "compatible", "the", "ge", "general", "electric"
}

def clean_title_for_amazon(title: str) -> str:
    # 1) Lowercase for normalization
    t = title.lower()

    # 2) Remove part numbers like WE1X1192, WH7X110, WH8X305, etc.
    # Pattern: 2+ letters + 2+ digits (common appliance parts format)
    t = re.sub(r"[a-z]{2,}[0-9]{2,}", " ", t)

    # 3) Remove the "fits:" / "for:" / "replaces:" parts
    t = re.sub(r"(fits:|for:|replaces:)", " ", t)

    # 4) Remove any remaining punctuation
    t = re.sub(r"[^a-z\s]", " ", t)

    # 5) Tokenize
    tokens = t.split()

    # 6) Filter out stop words
    tokens = [word for word in tokens if word not in STOP_WORDS and len(word) > 2]

    # 7) Keep only 2–4 important words
    if len(tokens) > 4:
        tokens = tokens[:4]

    # 8) Return cleaned title
    cleaned = " ".join(tokens).strip()

    return cleaned