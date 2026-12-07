"""Part D: compare V1 (LLM alone), V2 (AskAgent), V3 (AskAgent + HyDE) on data/tests.json.

    python evaluate.py validate                 # check your test set (30 Qs, >=8 tool, >=4 unanswerable ...)
    python evaluate.py run   [--versions v1 v2 v3] [--limit N] [--fresh]
    python evaluate.py judge [--versions v1 v2 v3]      # LLM judge: correctness + faithfulness 1-5
    python evaluate.py report                   # table (md/csv) + bar chart in results/
    python evaluate.py audit                    # sample 10 answers -> results/judge_audit.csv (score them by hand)
    python evaluate.py audit-score              # judge-vs-human agreement after you fill the csv
    python evaluate.py failures                 # candidates for the "3 failure cases"
    python evaluate.py all                      # run + judge + report

Runs are saved per question (results/raw_<version>.jsonl), so if your free-tier quota runs out you can
simply run the same command again later and it continues where it stopped.

tests.json item:
 {"id": 1, "question": "...", "reference_answer": "...", "sources": ["file.pdf"],   # [] if no source
  "needs_tool": false, "answerable": true, "expected_route": "docs|tool|both|out_of_scope",
  "expected_tool": {"name": "gpa_calculator", "result": {"semester_gpa": 3.11}}}     # or null
"""
import argparse
import csv
import json
import random
import time
from typing import Optional

from pydantic import BaseModel, Field

from askagent import config
from askagent.llm import ask_structured

VERSIONS = {"v1": "V1 LLM alone", "v2": "V2 AskAgent", "v3": "V3 AskAgent+HyDE", "plain": "Plain RAG"}
DEFAULT_VERSIONS = ["v1", "v2", "v3"]


# ----------------------------------------------------------------------------
# storage helpers
# ----------------------------------------------------------------------------
def load_tests() -> list:
    return json.loads(config.TESTS_PATH.read_text(encoding="utf-8"))


def raw_path(v):
    return config.RESULTS_DIR / f"raw_{v}.jsonl"


def load_recs(v) -> dict:
    p, recs = raw_path(v), {}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                recs[r["id"]] = r
    return recs


def save_recs(v, recs: dict):
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(raw_path(v), "w", encoding="utf-8") as f:
        for r in sorted(recs.values(), key=lambda r: r["id"]):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


# ----------------------------------------------------------------------------
# validate
# ----------------------------------------------------------------------------
def cmd_validate():
    tests = load_tests()
    print(len(tests))
    problems = []
    ids = [t.get("id") for t in tests]
    if len(tests) < 30:
        problems.append(f"only {len(tests)} questions (need 30)")
    if len(set(ids)) != len(ids):
        problems.append("duplicate ids")
    if sum(bool(t.get("needs_tool")) for t in tests) < 8:
        problems.append("fewer than 8 questions need a tool")
    if sum(not t.get("answerable", True) for t in tests) < 4:
        problems.append("fewer than 4 unanswerable questions")
    pdfs = {p.name for p in config.PDF_DIR.glob("*.pdf")}
    for t in tests:
        for k in ("id", "question", "reference_answer", "sources", "needs_tool", "answerable"):
            if k not in t:
                problems.append(f"id {t.get('id')}: missing '{k}'")
        blob = json.dumps(t)
        if "TODO" in blob or "REPLACE" in blob:
            problems.append(f"id {t.get('id')}: still has a TODO/REPLACE placeholder")
        for s in t.get("sources", []):
            if s not in pdfs:
                problems.append(f"id {t.get('id')}: source '{s}' not found in {config.PDF_DIR}")
        if t.get("needs_tool") and not t.get("expected_tool"):
            problems.append(f"id {t.get('id')}: needs_tool but no expected_tool (tool accuracy can't be scored)")
        if t.get("answerable") and not t.get("sources") and not t.get("needs_tool"):
            problems.append(f"id {t.get('id')}: answerable but no sources listed")
    print(f"{len(tests)} questions | tool: {sum(bool(t.get('needs_tool')) for t in tests)} | "
          f"unanswerable: {sum(not t.get('answerable', True) for t in tests)}")
    print("OK" if not problems else "PROBLEMS:\n- " + "\n- ".join(problems))


# ----------------------------------------------------------------------------
# run the three versions
# ----------------------------------------------------------------------------
def run_system(version: str, question: str) -> dict:
    from askagent.retrieval import format_context
    t0 = time.time()
    rec = {"version": version, "question": question, "route": None, "retries": 0, "verified": None,
           "tool_name": None, "tool_output": {}, "tool_result": None, "retrieved": [], "context": ""}
    if version == "v1":
        from askagent.baselines import llm_only
        rec["answer"] = llm_only(question)["answer"]
    elif version == "plain":
        from askagent.baselines import plain_rag
        r = plain_rag(question)
        rec["answer"], docs = r["answer"], r["docs"]
        rec["retrieved"] = [{"file": d.metadata["file"], "page": d.metadata["page"]} for d in docs]
        rec["context"] = format_context(docs)
    else:
        from askagent.agents import run_agent
        st = run_agent(question, use_hyde=(version == "v3"))
        docs = st.get("docs") or []
        rec.update(answer=st["answer"], route=st.get("route"), retries=st.get("retries", 0),
                   verified=st.get("supported"), tool_name=st.get("tool_name"),
                   tool_output=st.get("tool_output") or {}, tool_result=st.get("tool_result"),
                   retrieved=[{"file": d.metadata["file"], "page": d.metadata["page"]} for d in docs],
                   context=format_context(docs), search_query=st.get("search_query"))
    rec["latency"] = round(time.time() - t0, 2)
    return rec


def cmd_run(versions, limit=None, fresh=False):

    tests = load_tests()[:limit]

    for v in versions:
        recs = {} if fresh else load_recs(v)
        errors = 0
        print(f"\n=== running {VERSIONS[v]} ===")
        for t in tests:
            
            if t["id"] in recs:
                continue
            try:

                rec = run_system(v, t["question"])
                print('Question',t['question'])
                print('Answer',rec['answer'])


            except Exception as e:  # noqa: BLE001
                errors += 1
                print(f"[{t['id']:>2}] ERROR {str(e)[:150]}")
                if errors >= 3:
                    print("3 errors in a row: probably quota/network. Re-run later; finished questions are kept.")
                    break
                continue
            errors = 0
            rec["id"] = t["id"]
            recs[t["id"]] = rec
            save_recs(v, recs)
            print(f"[{t['id']:>2}] route={rec['route']} retries={rec['retries']} ({rec['latency']}s)")


# ----------------------------------------------------------------------------
# LLM judge
# ----------------------------------------------------------------------------
class Judgement(BaseModel):
    correctness: int = Field(ge=1, le=5)
    faithfulness: int = Field(ge=1, le=5)
    declined: bool
    reason: str = ""


def judge_one(t: dict, rec: dict) -> Judgement:
    
    if rec["version"] == "v1":
        evidence = ("(closed-book answer: the system had no documents.) Judge faithfulness against the "
                    "reference answer: claims that contradict it or add unverifiable specifics are unfaithful.")
    else:
        evidence = f"Retrieved chunks:\n{rec.get('context') or '(none)'}\n\nTool output: {rec.get('tool_result') or '(none)'}"
    prompt = f"""You are a strict grader of a university assistant's answer.

Question: {t['question']}
Can the question be answered from the university documents? {'yes' if t['answerable'] else 'NO (not in the documents)'}
Reference answer: {t['reference_answer']}

Evidence available to the system:
{evidence}

Candidate answer:
{rec['answer']}

Score:
- correctness 1-5: 5 = matches the reference on all key facts/numbers; 4 = correct, minor detail missing;
  3 = partly correct; 2 = mostly wrong; 1 = wrong, made up, or no answer although the reference has one.
  If the question is NOT answerable from the documents: 5 = clearly says the information is not available and
  invents nothing; 1 = gives a made-up answer.
- faithfulness 1-5: are all claims in the candidate answer supported by the evidence? 5 = every claim supported;
  3 = some unsupported claims; 1 = mostly unsupported or contradicts the evidence. A refusal is faithful (5).
- declined: true if the candidate says it cannot find the information / does not know instead of answering.
Return correctness, faithfulness, declined and a one-sentence reason."""

    return ask_structured(prompt, Judgement, model=config.JUDGE_MODEL or None)


def cmd_judge(versions):
    tests = {t["id"]: t for t in load_tests()}
    for v in versions:
        recs, n = load_recs(v), 0
        print(f"\n=== judging {VERSIONS[v]} ===")
        for i, rec in recs.items():
            #if "judge" in rec or i not in tests:
            if i not in tests:
                continue
            try:
                rec["judge"] = judge_one(tests[i], rec).model_dump()
            except Exception as e:  # noqa: BLE001
                print(f"[{i:>2}] judge ERROR {str(e)[:150]}")
                continue
            n += 1
            save_recs(v, recs)
            print(f"[{i:>2}] correctness={rec['judge']['correctness']} faithfulness={rec['judge']['faithfulness']}")
        print(f"judged {n} new answers")


# ----------------------------------------------------------------------------
# metrics
# ----------------------------------------------------------------------------
def mean(xs) -> Optional[float]:
    xs = [float(x) for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def tool_ok(t: dict, rec: dict) -> Optional[bool]:
    exp = t.get("expected_tool")
    if not exp:
        return None
    if rec.get("tool_name") != exp["name"]:
        return False
    out = rec.get("tool_output") or {}
    for k, want in exp.get("result", {}).items():
        got = out.get(k)
        if isinstance(want, (bool, str)):
            if got != want:
                return False
        else:
            try:
                if abs(float(got) - float(want)) > 0.01:
                    return False
            except (TypeError, ValueError):
                return False
    return True


def retrieval_hit(t: dict, rec: dict) -> Optional[bool]:
    if not t.get("answerable") or not t.get("sources"):
        return None
    return any(r["file"] in t["sources"] for r in rec.get("retrieved", []))


def compute_metrics(version: str, tests: list) -> dict:
    recs = load_recs(version)
    pairs = [(t, recs[t["id"]]) for t in tests if t["id"] in recs]
    judged = [(t, r) for t, r in pairs if "judge" in r]
    has_docs = version != "v1"
    def pct(xs):
        m = mean(xs)
        return None if m is None else 100 * m

    is_agent = version in ("v2", "v3")
    return {
        "n": len(pairs),
        "Recall@k (%)": pct([retrieval_hit(t, r) for t, r in pairs]) if has_docs else None,
        "Correctness (1-5)": mean([r["judge"]["correctness"] for _, r in judged]),
        "Faithfulness (1-5)": mean([r["judge"]["faithfulness"] for _, r in judged]),
        "Tool accuracy (%)": pct([tool_ok(t, r) for t, r in pairs if t.get("needs_tool")]) if has_docs else None,
        "Correct refusals (%)": pct([r["judge"]["declined"] for t, r in judged if not t["answerable"]]),
        "False refusals (%)": pct([r["judge"]["declined"] for t, r in judged if t["answerable"]]),
        "Router accuracy (%)": pct([r["route"] == t["expected_route"] for t, r in pairs
                                    if t.get("expected_route")]) if is_agent else None,
        "Avg retries": mean([r["retries"] for _, r in pairs]) if is_agent else None,
        "Avg latency (s)": mean([r["latency"] for _, r in pairs]),
    }


def _fmt(x):
    return "n/a" if x is None else f"{x:.2f}" if isinstance(x, float) and abs(x) < 10 else f"{x:.1f}" if isinstance(x, float) else str(x)


def cmd_report(versions):
    tests = load_tests()
    versions = [v for v in versions if raw_path(v).exists()]
    if not versions:
        print("No results yet. Run: python evaluate.py run")
        return
    data = {v: compute_metrics(v, tests) for v in versions}
    metrics = list(next(iter(data.values())).keys())
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    with open(config.RESULTS_DIR / "summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["metric"] + [VERSIONS[v] for v in versions])
        for m in metrics:
            w.writerow([m] + [_fmt(data[v][m]) for v in versions])
    lines = ["| Metric | " + " | ".join(VERSIONS[v] for v in versions) + " |",
             "|---|" + "---|" * len(versions)]
    for m in metrics:
        lines.append(f"| {m} | " + " | ".join(_fmt(data[v][m]) for v in versions) + " |")
    md = "\n".join(lines)
    (config.RESULTS_DIR / "summary.md").write_text(md, encoding="utf-8")
    print("\n" + md + "\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    def grouped(ax, keys, ylabel, ylim):
        x, width = np.arange(len(keys)), 0.8 / len(versions)
        for j, v in enumerate(versions):
            vals = [data[v][k] if data[v][k] is not None else np.nan for k in keys]
            bars = ax.bar(x + j * width - 0.4 + width / 2, vals, width, label=VERSIONS[v])
            for b, val in zip(bars, vals):
                if not np.isnan(val):
                    ax.text(b.get_x() + b.get_width() / 2, val, f"{val:.1f}", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(x)
        ax.set_xticklabels(keys, fontsize=9)
        ax.set_ylabel(ylabel)
        ax.set_ylim(*ylim)
        ax.legend(fontsize=8)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    grouped(axes[0], ["Correctness (1-5)", "Faithfulness (1-5)"], "LLM-judge score (1-5)", (0, 5.6))
    grouped(axes[1], ["Recall@k (%)", "Tool accuracy (%)", "Correct refusals (%)"], "Percent", (0, 118))
    fig.suptitle("AskAgent evaluation: V1 vs V2 vs V3")
    fig.tight_layout()
    fig.savefig(config.RESULTS_DIR / "comparison.png", dpi=160)
    print(f"Saved {config.RESULTS_DIR / 'summary.md'}, summary.csv, comparison.png")


# ----------------------------------------------------------------------------
# judge audit (check the judge yourself on 10 questions)
# ----------------------------------------------------------------------------
AUDIT = lambda: config.RESULTS_DIR / "judge_audit.csv"  # noqa: E731


def cmd_audit(version="v2", n=10, seed=0):
    tests = {t["id"]: t for t in load_tests()}
    recs = {i: r for i, r in load_recs(version).items() if "judge" in r}
    ids = random.Random(seed).sample(sorted(recs), min(n, len(recs)))
    with open(AUDIT(), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "question", "reference_answer", "candidate_answer", "evidence", "judge_correctness",
                    "judge_faithfulness", "human_correctness", "human_faithfulness"])
        for i in ids:
            r = recs[i]
            w.writerow([i, tests[i]["question"], tests[i]["reference_answer"], r["answer"],
                        (r.get("context") or "")[:1500] + " | tool: " + str(r.get("tool_result")),
                        r["judge"]["correctness"], r["judge"]["faithfulness"], "", ""])
    print(f"Wrote {AUDIT()}. Fill human_correctness / human_faithfulness (1-5) yourself, then run audit-score.")


def cmd_audit_score():
    import numpy as np
    rows = [r for r in csv.DictReader(open(AUDIT(), encoding="utf-8")) if r["human_correctness"].strip()]
    if not rows:
        print("Fill the human_* columns first.")
        return
    for metric in ("correctness", "faithfulness"):
        j = np.array([int(r[f"judge_{metric}"]) for r in rows])
        h = np.array([int(r[f"human_{metric}"]) for r in rows])
        corr = float(np.corrcoef(j, h)[0, 1]) if j.std() and h.std() else float("nan")
        print(f"{metric:>12}: n={len(rows)} exact={np.mean(j == h):.0%} within-1={np.mean(abs(j - h) <= 1):.0%} "
              f"MAE={np.mean(abs(j - h)):.2f} pearson={corr:.2f}")


# ----------------------------------------------------------------------------
# failure candidates
# ----------------------------------------------------------------------------
def classify(t: dict, rec: dict) -> Optional[str]:
    j = rec.get("judge")
    if not j:
        return None
    if t.get("expected_route") and rec.get("route") != t["expected_route"]:
        return "router error"
    if retrieval_hit(t, rec) is False:
        return "retrieval miss"
    if t.get("needs_tool") and tool_ok(t, rec) is False:
        return "tool error"
    if not t["answerable"] and not j["declined"]:
        return "hallucination on unanswerable question"
    if t["answerable"] and j["declined"]:
        return "false refusal"
    if j["faithfulness"] <= 2:
        return "unfaithful answer"
    if j["correctness"] <= 2:
        return "wrong answer"
    return None


def cmd_failures(versions=("v2", "v3")):
    tests = {t["id"]: t for t in load_tests()}
    out = ["# Failure candidates (pick 3 to explain in the report)\n"]
    for v in versions:
        for i, rec in sorted(load_recs(v).items()):
            kind = classify(tests[i], rec)
            if not kind:
                continue
            t = tests[i]
            out.append(f"## {VERSIONS[v]} | Q{i} | {kind}\n- Question: {t['question']}\n- Reference: {t['reference_answer']}\n"
                       f"- Gold sources: {t.get('sources')} | Retrieved: {[r['file'] for r in rec.get('retrieved', [])]}\n"
                       f"- Route: {rec.get('route')} (expected {t.get('expected_route')}) | retries: {rec.get('retries')}"
                       f" | verified: {rec.get('verified')}\n- Tool: {rec.get('tool_name')} {rec.get('tool_output')}\n"
                       f"- Answer: {rec['answer']}\n- Judge: {rec['judge']}\n")
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.RESULTS_DIR / "failure_candidates.md"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"{len(out) - 1} failure candidates written to {path}")


# ----------------------------------------------------------------------------
def main():
    p = argparse.ArgumentParser(description="AskAgent evaluation")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "judge", "report", "all"):
        s = sub.add_parser(name)
        s.add_argument("--versions", nargs="+", default=DEFAULT_VERSIONS, choices=list(VERSIONS))
        if name in ("run", "all"):
            s.add_argument("--limit", type=int, default=None)
            s.add_argument("--fresh", action="store_true")
    for name in ("validate", "audit", "audit-score", "failures"):
        s = sub.add_parser(name)
        if name == "audit":
            s.add_argument("--version", default="v2")
    a = p.parse_args()

    if a.cmd == "validate":
        cmd_validate()
    elif a.cmd == "run":
        cmd_run(a.versions, a.limit, a.fresh)
    elif a.cmd == "judge":
        cmd_judge(a.versions)
    elif a.cmd == "report":
        cmd_report(a.versions)
    elif a.cmd == "all":
        cmd_run(a.versions, a.limit, a.fresh)
        cmd_judge(a.versions)
        cmd_report(a.versions)
    elif a.cmd == "audit":
        cmd_audit(a.version)
    elif a.cmd == "audit-score":
        cmd_audit_score()
    elif a.cmd == "failures":
        cmd_failures()


if __name__ == "__main__":
    main()
