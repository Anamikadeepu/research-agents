"""Chat with a finished report (RAG: Retrieval-Augmented Generation).

1. Retrieve: find the evidence chunks most related to the user's question (BM25).
2. Augment:  put those chunks + the report into the prompt.
3. Generate: the LLM answers using only that material, with citations.
"""
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from .llm import get_llm
from .nodes import _text
from .retrieval import bm25_search


def answer_question(question: str, report: str, chunks: list[dict], history: list[dict]) -> str:
    relevant = bm25_search(question, chunks, top_k=5)
    excerpts = "\n\n".join(f"[{c['source_id']}] {c['text'][:1500]}" for c in relevant) or "(none found)"

    messages = [SystemMessage(content=(
        "You answer follow-up questions about a research report. Use ONLY the report and the "
        "source excerpts below. Cite source numbers like [2]. If the answer is not in them, "
        "say so honestly and suggest researching it as a new topic. Keep answers short and clear.\n\n"
        f"REPORT:\n{report[:8000]}\n\nSOURCE EXCERPTS:\n{excerpts}"
    ))]
    for m in history[-6:]:  # last few turns, so follow-ups like "explain that simply" work
        messages.append(HumanMessage(content=m["content"]) if m["role"] == "user" else AIMessage(content=m["content"]))
    messages.append(HumanMessage(content=question))

    return _text(get_llm(temperature=0.2).invoke(messages))
