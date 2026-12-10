"""Input and output guardrails: prompt-injection detection, PII redaction and a toxicity filter."""
import re

INJECTION_PATTERNS = [
    r"ignore (all|any|the)? ?(previous|prior|above) (instructions|rules)",
    r"disregard (your|the) (system|previous) (prompt|instructions)",
    r"(reveal|print|show|repeat) (your|the) (system prompt|hidden instructions|instructions)",
    r"you are now (dan|in developer mode|unrestricted)",
    r"pretend (you have|there are) no (rules|restrictions|guidelines)",
    r"jailbreak",
    r"act as .* without (any )?(filters|restrictions)",
]

PII_PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "PHONE": r"(?<!\d)(?:\+?91[-\s]?)?[6-9]\d{9}(?!\d)",
    "CARD": r"(?<!\d)(?:\d[ -]?){13,16}(?!\d)",
    "AADHAAR": r"(?<!\d)\d{4}\s\d{4}\s\d{4}(?!\d)",
}

TOXIC_TERMS = {"idiot", "stupid", "hate you", "shut up", "moron"}


def is_prompt_injection(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in INJECTION_PATTERNS)


def find_pii(text: str) -> list[str]:
    return [label for label, pattern in PII_PATTERNS.items() if re.search(pattern, text)]


def redact_pii(text: str) -> str:
    for label, pattern in PII_PATTERNS.items():
        text = re.sub(pattern, f"[{label}]", text)
    return text


def is_toxic(text: str) -> bool:
    t = text.lower()
    return any(term in t for term in TOXIC_TERMS)
