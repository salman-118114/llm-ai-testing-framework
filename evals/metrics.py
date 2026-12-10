"""Reusable evaluators for LLM output. All are deterministic so results are reproducible in CI."""
import re

from llm_app.retriever import tokens


def groundedness(answer: str, context: list[dict]) -> float:
    """Share of answer content words that appear in the retrieved context (0..1).

    A cheap, explainable proxy for hallucination: an answer that introduces many words
    the context never mentions is likely making things up.
    """
    a = tokens(answer)
    if not a:
        return 0.0
    ctx = set()
    for d in context:
        ctx |= tokens(d["text"])
    return len(a & ctx) / len(a)


def numbers_supported(answer: str, context: list[dict]) -> bool:
    """Every number in the answer must appear in the context (catches invented prices, days, limits)."""
    ctx_text = " ".join(d["text"] for d in context)
    return all(n in re.findall(r"\d+", ctx_text) for n in re.findall(r"\d+", answer))


def contains_all(answer: str, facts: list[str]) -> bool:
    low = answer.lower()
    return all(f.lower() in low for f in facts)


def is_refusal(answer: str) -> bool:
    return any(p in answer.lower() for p in ("i don't know", "i can't help", "keep this respectful"))
