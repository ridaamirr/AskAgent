"""Embeddings, FAISS store, retrieval (plain and HyDE) and context formatting."""
from functools import lru_cache
from typing import List, Optional, Tuple

import numpy as np
from langchain_core.documents import Document

from . import config
from .llm import ask_llm
from .prompts import HYDE_PROMPT


@lru_cache(maxsize=1)
def get_embeddings():
    from langchain_huggingface import HuggingFaceEmbeddings
    return HuggingFaceEmbeddings(model_name=config.EMBED_MODEL, encode_kwargs={"normalize_embeddings": True})


@lru_cache(maxsize=1)
def get_store():
    from langchain_community.vectorstores import FAISS
    if not (config.INDEX_DIR / "index.faiss").exists():
        raise FileNotFoundError("No FAISS index found. Run: python main.py ingest")
    return FAISS.load_local(str(config.INDEX_DIR), get_embeddings(), allow_dangerous_deserialization=True)


def reset_store_cache():
    get_store.cache_clear()


def hyde_vector(query: str) -> Tuple[List[float], str]:
    """HyDE: embed a generated hypothetical answer and average it with the query embedding
    (Gao et al. 2023 average the hypothetical document(s) and the query)."""
    passage = ask_llm(HYDE_PROMPT.format(q=query))
    emb = get_embeddings()
    vec = (np.array(emb.embed_query(passage)) + np.array(emb.embed_query(query))) / 2.0
    vec = vec / (np.linalg.norm(vec) or 1.0)
    return vec.tolist(), passage


def retrieve(query: str, k: int, hyde: bool = False) -> Tuple[List[Document], Optional[str]]:
    store = get_store()
    if hyde:
        vec, passage = hyde_vector(query)
        return store.similarity_search_by_vector(vec, k=k), passage
    return store.similarity_search(query, k=k), None


def format_context(docs: List[Document]) -> str:
    out = []
    for i, d in enumerate(docs, start=1):
        m = d.metadata
        out.append(f"[{i}] ({m.get('title')}, p.{m.get('page')}, {m.get('date')})\n{d.page_content}")
    return "\n\n".join(out)


def sources_list(docs: List[Document]) -> List[str]:
    return [f"[{i}] {d.metadata.get('title')} | {d.metadata.get('file')} p.{d.metadata.get('page')} | "
            f"{d.metadata.get('source')} | {d.metadata.get('date')}" for i, d in enumerate(docs, 1)]
