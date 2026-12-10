"""Tiny keyword retriever over a JSON knowledge base (stands in for a vector store)."""
import json
import re
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"
STOPWORDS = set("a an the is are do does how what when can i my to of for in on and or you your it be with".split())


def tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS}


class Retriever:
    def __init__(self, path: Path = KB_PATH):
        self.docs = json.loads(Path(path).read_text())

    def search(self, query: str, k: int = 2, min_score: int = 1) -> list[dict]:
        q = tokens(query)
        scored = []
        for doc in self.docs:
            score = len(q & tokens(doc["title"] + " " + doc["text"]))
            if score >= min_score:
                scored.append((score, doc))
        scored.sort(key=lambda s: -s[0])
        return [d for _, d in scored[:k]]
