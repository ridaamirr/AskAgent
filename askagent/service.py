"""Thin, JSON-friendly wrapper around the agent graph. A frontend (Streamlit, Gradio, React via FastAPI)
only needs this: AskAgentService().answer("question") -> dict."""
from typing import Optional

from .agents import run_agent


def format_result(st: dict) -> dict:
    docs = st.get("docs") or []
    return {
        "question": st.get("question"),
        "answer": st.get("answer"),
        "route": st.get("route"),
        "route_reason": st.get("route_reason"),
        "verified": st.get("supported"),
        "retries": st.get("retries", 0),
        "search_query": st.get("search_query"),
        "hypothetical_doc": st.get("hypothetical_doc"),
        "sources": [{
            "n": i, "title": d.metadata.get("title"), "file": d.metadata.get("file"),
            "page": d.metadata.get("page"), "source": d.metadata.get("source"),
            "date": d.metadata.get("date"), "snippet": d.page_content[:300]} for i, d in enumerate(docs, 1)],
        "tool": ({"name": st.get("tool_name"), "args": st.get("tool_args"), "output": st.get("tool_output")}
                 if st.get("tool_name") else None),
        "trace": st.get("trace", []),
    }


class AskAgentService:
    def __init__(self, use_hyde: bool = False):
        self.use_hyde = use_hyde

    def answer(self, question: str, use_hyde: Optional[bool] = None) -> dict:
        hyde = self.use_hyde if use_hyde is None else use_hyde
        return format_result(run_agent(question, use_hyde=hyde))
