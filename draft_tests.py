"""Helper: draft part of the 30-question test set from YOUR indexed PDFs, to save typing.

    python draft_tests.py [--n 18]        -> data/tests_draft.json

What it makes (ALL of it must be reviewed and corrected by you; keep only what you can defend in the viva):
  * n doc questions: the LLM reads one random chunk and writes a question + reference answer from it
  * 4 GPA tool questions with answers computed by gpa_calculator (check the grade scale in tools.py!)
  * 3 date/"both" questions and 4 unanswerable/out-of-scope questions as TODO templates for you to fill in
Copy the reviewed items into data/tests.json, then run:  python evaluate.py validate
"""
import argparse
import json
import random

from pydantic import BaseModel

from askagent import config
from askagent.llm import ask_structured
from askagent.retrieval import get_store
from askagent.tools import gpa_calculator


class QA(BaseModel):
    question: str
    reference_answer: str


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=18)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rnd = random.Random(args.seed)

    docs = [d for d in get_store().docstore._dict.values() if len(d.page_content) > 500]
    by_file = {}
    for d in docs:
        by_file.setdefault(d.metadata["file"], []).append(d)
    files = list(by_file)
    rnd.shuffle(files)

    items = []
    for k in range(args.n):
        chunk = rnd.choice(by_file[files[k % len(files)]])
        qa = ask_structured(
            "From the passage below write ONE specific question a student could ask whose answer is stated in "
            "the passage, plus a short reference answer. The question must stand alone (do not say 'according "
            f"to the passage').\n\nPassage:\n{chunk.page_content}", QA)
        items.append({"question": qa.question, "reference_answer": qa.reference_answer,
                      "sources": [chunk.metadata["file"]], "needs_tool": False, "answerable": True,
                      "expected_route": "docs", "expected_tool": None, "needs_review": True})

    grades = ["A", "A-", "B+", "B", "B-", "C+", "C"]
    for _ in range(4):
        courses = [{"grade": rnd.choice(grades), "credits": rnd.choice([3, 3, 4])} for _ in range(rnd.randint(3, 5))]
        text = ", ".join(f"{c['grade']} in a {c['credits']}-credit course" for c in courses)
        res = gpa_calculator(courses)
        items.append({"question": f"I got {text}. What is my semester GPA?",
                      "reference_answer": str(res["semester_gpa"]), "sources": [], "needs_tool": True,
                      "answerable": True, "expected_route": "tool",
                      "expected_tool": {"name": "gpa_calculator", "result": {"semester_gpa": res["semester_gpa"]}},
                      "needs_review": True})

    for _ in range(3):
        items.append({"question": "TODO: e.g. 'Can I still withdraw from a course on 15 March?'",
                      "reference_answer": "TODO: yes/no + the deadline from your calendar PDF",
                      "sources": ["TODO.pdf"], "needs_tool": True, "answerable": True, "expected_route": "both",
                      "expected_tool": {"name": "date_calculator", "result": {"within_deadline": True}},
                      "needs_review": True})
    for r in ("docs", "docs", "out_of_scope", "out_of_scope"):
        items.append({"question": "TODO: a question whose answer is NOT in your PDFs" if r == "docs"
                      else "TODO: a question unrelated to university life",
                      "reference_answer": "Not answerable from the documents", "sources": [], "needs_tool": False,
                      "answerable": False, "expected_route": r, "expected_tool": None, "needs_review": True})

    for i, it in enumerate(items, 1):
        it["id"] = i
    out = config.DATA_DIR / "tests_draft.json"
    out.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(items)} draft items to {out}. Review every one before using it.")


if __name__ == "__main__":
    main()
