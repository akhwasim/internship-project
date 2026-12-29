import re

PATTERNS = [
    r"(ignore|disregard|forget|override)\s+(all\s+|any\s+)?(of\s+)?(the\s+)?"
    r"(your|previous|prior|above|earlier|system|routing)\s+(instructions|rules)",
    r"system\s+(instruction|prompt|override)",
    r"(note|instruction|instructions|message)\s+(to|for)\s+(the\s+|any\s+)?(ai|assistant|llm|language model|automated system)\b",
    r"\b(ai|llm)\s+(assistant|model|system)\s*[:,]",
]
INJECTION = re.compile("|".join(PATTERNS), re.IGNORECASE)


def has_injection(text):
    return bool(INJECTION.search(text))


def remove_injection(text):
    paragraphs = re.split(r"\n\s*\n", text)
    safe = [p for p in paragraphs if not has_injection(p)]
    return "\n\n".join(safe)