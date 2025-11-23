import re

STOP_WORDS = {
    "for", "fits", "fit", "replaces", "replacement", "with", "part",
    "number", "no", "compatible", "the", "ge", "general", "electric"
}

def clean_title_for_amazon(title: str, max_words: int = 4) -> str:
    """
    Clean the product title for Amazon.
    """
    if not title:
        return ""

    t = title.lower()
    t = re.sub(r"[a-z]{2,}[0-9]{2,}", " ", t)
    t = re.sub(r"(fits:|for:|replaces:)", " ", t)
    t = re.sub(r"[^a-z\s]", " ", t)
    
    tokens = t.split()
    tokens = [word for word in tokens if word not in STOP_WORDS and len(word) > 2]
    
    if len(tokens) > max_words:
        tokens = tokens[:max_words]
        
    return " ".join(tokens).strip()

