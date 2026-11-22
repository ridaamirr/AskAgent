"""V1 (LLM alone) and an optional plain-RAG baseline (no router / tools / verifier)."""
import datetime as dt

from . import config
from .llm import ask_llm
from .prompts import ANSWER_RULES
from .retrieval import format_context, get_store


def llm_only(question: str) -> dict:
    prompt = (f"You are a campus assistant for {config.INSTITUTION}. Answer the student's question concisely "
              f"from your own knowledge. If you do not know, say you do not know. Do not make up facts.\n"
              f"Today's date: {dt.date.today().isoformat()}\nQuestion: {question}\nAnswer:")
    return {"answer": ask_llm(prompt), "docs": []}


def plain_rag(question: str, k: int = 4) -> dict:
    docs = get_store().similarity_search(question, k=k)
    prompt = f"{ANSWER_RULES}\n\nContext:\n{format_context(docs)}\n\nQuestion: {question}\nAnswer:"
    return {"answer": ask_llm(prompt), "docs": docs}
