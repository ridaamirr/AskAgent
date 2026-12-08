"""Part B (+ Part C): the LangGraph multi-agent graph.

Router -> Retrieval agent -> (Tool agent) -> Answer -> Verifier -> (retry retrieval, max 2) -> Finalize
Part C extension: HyDE (use_hyde=True) changes ONLY how the retrieval agent searches.
"""
import datetime as dt
from functools import lru_cache
from typing import List, Literal, Optional, TypedDict

from langchain_core.documents import Document
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from . import config
from .llm import ask_llm, ask_structured
from .prompts import ANSWER_RULES
from .retrieval import format_context, retrieve
from .tools import date_calculator, gpa_calculator


# ----------------------------------------------------------------------------
# State and schemas
# ----------------------------------------------------------------------------
class State(TypedDict, total=False):
    question: str
    route: str
    route_reason: str
    search_query: str
    hypothetical_doc: Optional[str]
    docs: List[Document]
    tool_name: str
    tool_args: dict
    tool_result: str
    tool_output: dict
    answer: str
    supported: bool
    feedback: str
    retries: int
    trace: List[dict]


class RouteDecision(BaseModel):
    route: Literal["docs", "tool", "both", "out_of_scope"]
    reason: str = ""


class Course(BaseModel):
    grade: str
    credits: float


class ToolPlan(BaseModel):
    tool: Literal["gpa_calculator", "date_calculator"]
    courses: Optional[List[Course]] = None
    prev_cgpa: Optional[float] = None
    prev_credits: Optional[float] = None
    operation: Optional[Literal["days_between", "add_days", "is_on_or_before", "is_between", "weekday"]] = None
    date1: Optional[str] = None
    date2: Optional[str] = None
    date3: Optional[str] = None
    days: Optional[int] = None


class Verdict(BaseModel):
    supported: bool
    unsupported_claims: List[str] = []
    suggested_search: str = ""


def today() -> str:
    return dt.date.today().isoformat()


def _trace(s: State, agent: str, detail: str) -> List[dict]:
    return (s.get("trace") or []) + [{"agent": agent, "detail": detail}]


# ----------------------------------------------------------------------------
# Agents (nodes)
# ----------------------------------------------------------------------------
def router_node(s: State) -> State:
    prompt = f"""You are the router of a university campus assistant (rules, policies, fees, academic calendar, courses). Classify the student's question:
- "docs": answerable from university documents (policies, fees, calendar, faculty, course catalogue, research projects, code of conduct etc.) without any calculation
- "tool": needs ONLY a calculation (GPA/CGPA from grades given in the question, or a date calculation with dates given in the question)
- "both": needs a fact from the documents AND a calculation (e.g. "Can I still withdraw on 15 March?" needs the withdrawal deadline from the calendar, then a date comparison)
- "out_of_scope": unrelated to university life (weather, trivia, coding help, medical/legal advice...)
Today is {today()}.
Question: {s['question']}
Give "route" and a one-sentence "reason"."""
    print(f"[router] prompt:\n{prompt}\n")
    d = ask_structured(prompt, RouteDecision)
    return {"route": d.route, "route_reason": d.reason, "retries": 0, "feedback": "",
            "trace": _trace(s, "router", f"{d.route}: {d.reason}")}


def make_retrieval_node(use_hyde: bool):
    def retrieval_node(s: State) -> State:
        retries = s.get("retries", 0)
        if s.get("feedback"):           # coming back from the verifier -> this is a retry
            retries += 1
            prompt = f"""Write a better search query for a university-documents index.
Question: {s['question']}
Previous query: {s.get('search_query')}
The verifier said these claims were NOT supported: {s['feedback']}
Return only the new query (keywords, no explanation)."""
        else:
            prompt = f"""Rewrite the student's question as a short keyword-rich search query for a
university-documents index (policies, fees, calendar, faculty, course catalogue, research projects, code of conduct etc.). Return only the query.
Question: {s['question']}"""
        print(f"[retrieval] prompt:\n{prompt}\n")
        query = ask_llm(prompt).strip().strip('"') or s["question"]
        k = min(config.MAX_K, config.TOP_K + retries)
        docs, hypo = retrieve(query, k, hyde=use_hyde)
        detail = f"query='{query}', k={k}, retrieved={len(docs)}" + (", HyDE" if use_hyde else "")
        return {"search_query": query, "hypothetical_doc": hypo, "docs": docs, "retries": retries,
                "trace": _trace(s, "retrieval", detail)}
    return retrieval_node


def tool_node(s: State) -> State:
    ctx = format_context(s["docs"]) if s.get("docs") else "(none)"
    prompt = f"""Choose ONE tool and fill its arguments from the question (and context if needed).
- gpa_calculator: courses=[{{grade, credits}}], optional prev_cgpa & prev_credits
- date_calculator: operation in days_between | add_days | is_on_or_before | is_between | weekday; dates as YYYY-MM-DD.
  "can I still do X on <date>?" -> is_on_or_before with date1 = the student's date and date2 = the deadline found in the context.
  "is <date> inside the window from A to B?" -> is_between with date1 = <date>, date2 = A, date3 = B.
  Resolve "today"/"tomorrow" using today = {today()}.
  If no year is given, use the year of the deadline in the context, else the current year.
Fields that do not apply must be null.
Context:
{ctx}

Question: {s['question']}"""
    name, args = "error", {}
    try:
        print(f"[tool] prompt:\n{prompt}\n")
        plan = ask_structured(prompt, ToolPlan)
        name = plan.tool
        if name == "gpa_calculator":
            if not plan.courses:
                raise ValueError("no courses/grades found in the question")
            args = {"courses": [c.model_dump() for c in plan.courses],
                    "prev_cgpa": plan.prev_cgpa, "prev_credits": plan.prev_credits}
            out = gpa_calculator(**args)
        else:
            args = {"operation": plan.operation, "date1": plan.date1, "date2": plan.date2,
                    "date3": plan.date3, "days": plan.days}
            out = date_calculator(**args)
        return {"tool_name": name, "tool_args": args, "tool_result": str(out), "tool_output": out,
                "trace": _trace(s, "tool", f"{name}({args}) -> {out}")}
    except Exception as e:  # bad args, unknown grade, bad date ...
        return {"tool_name": name, "tool_args": args, "tool_result": f"Tool failed: {e}", "tool_output": {},
                "trace": _trace(s, "tool", f"FAILED: {e}")}


def answer_node(s: State) -> State:
    ctx = format_context(s["docs"]) if s.get("docs") else "(no documents retrieved)"
    tool = (f"[T] {s['tool_name']}({s['tool_args']}) -> {s['tool_result']}"
            if s.get("tool_result") else "(no tool used)")
    prompt = f"""{ANSWER_RULES}
Today's date is {today()}.

Context:
{ctx}

Tool result:
{tool}

Question: {s['question']}
Answer:"""
    print(f"[answer] prompt:\n{prompt}\n")
    ans = ask_llm(prompt)
    return {"answer": ans, "trace": _trace(s, "answer", ans[:120].replace("\n", " "))}


def verifier_node(s: State) -> State:
    ctx = format_context(s["docs"]) if s.get("docs") else "(none)"
    prompt = f"""You are a strict fact-checker. Check whether EVERY claim in the answer is supported
by the numbered context chunks or the tool result.
- If the answer says the information is not in the documents, it is "supported" only if the context
  truly contains nothing relevant; if the context does contain the answer, mark supported=false.
- Wrong or missing citations, or facts not in the sources, mean supported=false.
List the unsupported claims, and suggest a better search query that could find the missing evidence.

Context:
{ctx}

Tool result: {s.get('tool_result', '(none)')}

Question: {s['question']}
Answer: {s['answer']}"""
    
    print(f"[verifier] prompt:\n{prompt}\n")
    v = ask_structured(prompt, Verdict)
    feedback = ""
    if not v.supported:   # never empty, otherwise the retry counter would not advance
        feedback = "; ".join(v.unsupported_claims) or v.suggested_search or "answer not supported by the sources"
    return {"supported": v.supported, "feedback": feedback,
            "trace": _trace(s, "verifier", "supported" if v.supported else f"NOT supported: {feedback[:150]}")}


def finalize_node(s: State) -> State:
    if not s.get("supported", True) and config.NOT_FOUND not in s["answer"]:
        return {"answer": s["answer"] + "\n\n(Note: this answer could not be fully verified against the sources.)"}
    return {}


def decline_node(s: State) -> State:
    return {"answer": "Sorry, I can only help with university rules, fees, the academic calendar, "
                      "courses, and GPA/date calculations, so I can't help with that question.",
            "docs": [], "trace": _trace(s, "router", "declined (out of scope)")}


# ----------------------------------------------------------------------------
# Graph
# ----------------------------------------------------------------------------
@lru_cache(maxsize=4)
def build_graph(use_hyde: bool = False):
    ret = "retrieval_hyde" if use_hyde else "retrieval_agent"   # separate name so the picture shows the extension

    def after_verify(s: State) -> str:
        can_search = s["route"] in ("docs", "both")
        if not s["supported"] and s["retries"] < config.MAX_RETRIES and can_search:
            return ret
        return "finalize"

    g = StateGraph(State)
    g.add_node("router", router_node)
    g.add_node(ret, make_retrieval_node(use_hyde))
    g.add_node("tool_agent", tool_node)
    g.add_node("answer", answer_node)
    g.add_node("verifier", verifier_node)
    g.add_node("finalize", finalize_node)
    g.add_node("decline", decline_node)

    g.add_edge(START, "router")
    g.add_conditional_edges("router", lambda s: s["route"], {
        "docs": ret, "both": ret, "tool": "tool_agent", "out_of_scope": "decline"})
    g.add_conditional_edges(ret, lambda s: "tool_agent" if s["route"] == "both" else "answer",
                            {"tool_agent": "tool_agent", "answer": "answer"})
    g.add_edge("tool_agent", "answer")
    g.add_edge("answer", "verifier")
    g.add_conditional_edges("verifier", after_verify, {ret: ret, "finalize": "finalize"})
    g.add_edge("finalize", END)
    g.add_edge("decline", END)
    return g.compile()


def run_agent(question: str, use_hyde: bool = False) -> State:
    return build_graph(use_hyde).invoke(
        {"question": question, "retries": 0, "feedback": "", "trace": []})


def save_graph_png(path: str = "graph.png", use_hyde: bool = False):
    graph = build_graph(use_hyde).get_graph()
    try:
        with open(path, "wb") as f:
            f.write(graph.draw_mermaid_png())     # renders via mermaid.ink (needs internet)
        print(f"Saved {path}")
    except Exception as e:  # noqa: BLE001
        mmd = path.rsplit(".", 1)[0] + ".mmd"
        with open(mmd, "w") as f:
            f.write(graph.draw_mermaid())
        print(f"PNG failed ({e}). Wrote {mmd}; paste it at https://mermaid.live to export a picture.")
