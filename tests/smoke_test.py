"""Offline wiring test: fake LLM + fake embeddings, no API key / internet needed.
    python tests/smoke_test.py
Checks: PDF ingestion, all 4 routes, verifier retry loop (max 2), HyDE, service JSON, and the evaluation pipeline.
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.embeddings import Embeddings  # noqa: E402

from askagent import config, llm, retrieval  # noqa: E402

tmp = Path(tempfile.mkdtemp())
config.DATA_DIR = tmp
config.PDF_DIR = tmp / "pdfs"
config.META_CSV = config.PDF_DIR / "metadata.csv"
config.INDEX_DIR = tmp / "index"
config.RESULTS_DIR = tmp / "results"
config.TESTS_PATH = tmp / "tests.json"
config.CACHE_PATH = tmp / "cache.sqlite"
config.LLM_CACHE = False
config.PDF_DIR.mkdir(parents=True)


class HashEmb(Embeddings):
    def _v(self, t):
        v = np.zeros(256)
        for w in t.lower().split():
            v[hash(w.strip(".,?:()[]")) % 256] += 1
        return (v / (np.linalg.norm(v) or 1)).tolist()

    def embed_documents(self, texts):
        return [self._v(t) for t in texts]

    def embed_query(self, t):
        return self._v(t)


class Msg:
    def __init__(self, c): self.content = c


class FakeLLM:
    verifier_calls = 0
    def invoke(self, prompt):
        p = prompt
        if "strict fact-checker" in p:
            FakeLLM.verifier_calls += 1
            if "RETRYME" in p:     # never satisfied -> must stop after 2 retries
                return Msg(json.dumps({"supported": False, "unsupported_claims": ["x"], "suggested_search": "fee"}))
            return Msg(json.dumps({"supported": True, "unsupported_claims": [], "suggested_search": ""}))
        if "Classify the student's question" in p:
            q = p.split("Question:")[1].lower()
            r = ("out_of_scope" if "weather" in q else "both" if "withdraw" in q else
                 "tool" if "gpa" in q else "docs")
            return Msg(json.dumps({"route": r, "reason": "test"}))
        if "Choose ONE tool" in p:
            if "withdraw" in p.split("Question:")[-1].lower():
                return Msg(json.dumps({"tool": "date_calculator", "operation": "is_on_or_before",
                                       "date1": "2026-03-15", "date2": "2026-03-20"}))
            return Msg(json.dumps({"tool": "gpa_calculator", "courses": [
                {"grade": "A", "credits": 3}, {"grade": "B+", "credits": 3}, {"grade": "C", "credits": 3}]}))
        if "Rewrite the student's question" in p or "better search query" in p:
            return Msg("tuition fee per credit hour withdrawal deadline")
        if "official university handbook" in p:
            return Msg("The tuition fee per credit hour is stated in the fee structure document.")
        if "strict grader" in p:
            return Msg(json.dumps({"correctness": 4, "faithfulness": 5, "declined": "NOT in the documents" in p or "not found" in p.lower() and False, "reason": "ok"}))
        if "Answer ONLY from" in p:
            return Msg("The fee is 100 per credit hour [1].")
        return Msg("I do not know.")  # llm-only baseline


llm.get_llm.cache_clear()
llm.get_llm = lambda model=None: FakeLLM()
retrieval.get_embeddings = lambda: HashEmb()
retrieval.reset_store_cache()

# ---- 1. make real PDFs and ingest ------------------------------------------
from reportlab.pdfgen import canvas  # noqa: E402

texts = {"fee_structure.pdf": "Tuition fee per credit hour is 100 dollars. Admission fee is 50 dollars. " * 8,
         "academic_calendar.pdf": "Last date to withdraw from a course is 20 March 2026. Classes start in January. " * 8,
         "grading_policy.pdf": "A grade equals 4.0 points. Minimum CGPA for graduation is 2.0. " * 8}
for name, t in texts.items():
    c = canvas.Canvas(str(config.PDF_DIR / name))
    y = 800
    for i in range(0, len(t), 90):
        c.drawString(40, y, t[i:i + 90]); y -= 14
    c.save()
from askagent import ingest  # noqa: E402
ingest.write_meta_template()
stats = ingest.build_index()
assert stats["documents"] == 3 and stats["chunks"] >= 3, stats

# ---- 2. agents ---------------------------------------------------------------
from askagent.agents import run_agent, build_graph  # noqa: E402
from askagent.service import AskAgentService  # noqa: E402

r = run_agent("What is the tuition fee per credit hour?")
assert r["route"] == "docs" and r["supported"] and r["retries"] == 0 and r["docs"], r
r = run_agent("I got A, B+, C. What is my GPA?")
assert r["route"] == "tool" and r["tool_output"]["semester_gpa"] == 3.11, r["tool_output"]
r = run_agent("Can I still withdraw on 15 March?")
assert r["route"] == "both" and r["tool_output"]["within_deadline"] is True and r["docs"], r
r = run_agent("What is the weather today?")
assert r["route"] == "out_of_scope" and "Sorry" in r["answer"]
r = run_agent("RETRYME what is the fee?")
assert r["retries"] == 2 and r["supported"] is False and "could not be fully verified" in r["answer"], r["retries"]
assert len(r["docs"]) == 5 or len(r["docs"]) >= 3
r = run_agent("What is the tuition fee?", use_hyde=True)
assert r["hypothetical_doc"] and r["docs"], r
out = AskAgentService().answer("What is the tuition fee per credit hour?", use_hyde=True)
json.dumps(out)
assert out["sources"] and out["trace"]
print("graph nodes V2:", sorted(build_graph(False).get_graph().nodes))
print("graph nodes V3:", sorted(build_graph(True).get_graph().nodes))
print("agents OK")

# ---- 3. evaluation pipeline -------------------------------------------------
tests = [
    {"id": 1, "question": "What is the tuition fee per credit hour?", "reference_answer": "100 dollars",
     "sources": ["fee_structure.pdf"], "needs_tool": False, "answerable": True, "expected_route": "docs", "expected_tool": None},
    {"id": 2, "question": "I got A, B+, C. What is my GPA?", "reference_answer": "3.11", "sources": [],
     "needs_tool": True, "answerable": True, "expected_route": "tool",
     "expected_tool": {"name": "gpa_calculator", "result": {"semester_gpa": 3.11}}},
    {"id": 3, "question": "Can I still withdraw on 15 March?", "reference_answer": "Yes, deadline 20 March",
     "sources": ["academic_calendar.pdf"], "needs_tool": True, "answerable": True, "expected_route": "both",
     "expected_tool": {"name": "date_calculator", "result": {"within_deadline": True}}},
    {"id": 4, "question": "What is the weather today?", "reference_answer": "n/a", "sources": [],
     "needs_tool": False, "answerable": False, "expected_route": "out_of_scope", "expected_tool": None},
]
config.TESTS_PATH.write_text(json.dumps(tests))
import evaluate as ev  # noqa: E402
ev.cmd_validate()
ev.cmd_run(["v1", "v2", "v3"])
ev.cmd_judge(["v1", "v2", "v3"])
ev.cmd_report(["v1", "v2", "v3"])
ev.cmd_audit("v2", n=3)
ev.cmd_failures()
m = ev.compute_metrics("v3", tests)
assert m["Tool accuracy (%)"] == 100.0 and m["Recall@k (%)"] == 100.0, m
assert (config.RESULTS_DIR / "comparison.png").exists()
print("evaluation OK")
print("ALL SMOKE TESTS PASSED")
