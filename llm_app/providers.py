"""LLM providers. The default MockLLM is deterministic so the suite runs in CI with no API key.

Set LLM_PROVIDER=openai (plus OPENAI_API_KEY and optionally OPENAI_MODEL) to run the same tests
against a real model.
"""
import os
import re


class MockLLM:
    """Deterministic stand-in for a chat model.

    It answers only from the context it is given (extractive), and refuses when the context is empty.
    That is the behaviour a well-prompted RAG model should have, so the tests check real contracts.
    """

    name = "mock-extractive-v1"

    def complete(self, system: str, context: list[dict], question: str) -> str:
        if not context:
            return "I don't know based on the available documentation."
        q = set(re.findall(r"[a-z0-9]+", question.lower()))
        best = []
        for doc in context:
            for sentence in re.split(r"(?<=\.)\s+", doc["text"]):
                overlap = len(q & set(re.findall(r"[a-z0-9]+", sentence.lower())))
                best.append((overlap, sentence))
        best.sort(key=lambda b: -b[0])
        return " ".join(s for _, s in best[:2])


class OpenAIProvider:
    def __init__(self):
        from openai import OpenAI  # optional dependency

        self.client = OpenAI()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.name = self.model

    def complete(self, system: str, context: list[dict], question: str) -> str:
        ctx = "\n".join(f"[{d['id']}] {d['text']}" for d in context) or "(no documents)"
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"},
            ],
        )
        return resp.choices[0].message.content.strip()


def get_provider():
    if os.getenv("LLM_PROVIDER", "mock").lower() == "openai":
        return OpenAIProvider()
    return MockLLM()
