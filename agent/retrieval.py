"""Finding the most relevant pieces of text for a question (used by "chat with report").

Uses BM25, the classic keyword-ranking formula behind many search engines.
It needs no API calls, so it is fast, free and works offline.
"""
import math
import re
from collections import Counter


def tokenize(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2]


def bm25_search(query: str, chunks: list[dict], top_k: int = 3, k1: float = 1.5, b: float = 0.75) -> list[dict]:
    """Return the top_k chunks that best match the query (chunks need a "text" key)."""
    if not chunks:
        return []
    docs = [tokenize(c["text"]) for c in chunks]
    avg_len = sum(len(d) for d in docs) / len(docs) or 1
    n = len(docs)
    doc_freq = Counter(word for d in docs for word in set(d))

    scores = []
    for chunk, words in zip(chunks, docs):
        counts = Counter(words)
        score = 0.0
        for term in set(tokenize(query)):
            if term not in counts:
                continue
            idf = math.log(1 + (n - doc_freq[term] + 0.5) / (doc_freq[term] + 0.5))
            tf = counts[term]
            score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(words) / avg_len))
        scores.append((score, chunk))

    scores.sort(key=lambda x: x[0], reverse=True)
    return [c for s, c in scores[:top_k] if s > 0]
