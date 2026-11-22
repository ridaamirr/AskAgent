"""AskAgent command line.

    python main.py meta                 # write data/pdfs/metadata.csv -> fill in title / source / date
    python main.py ingest               # PDFs -> chunks -> embeddings -> FAISS
    python main.py check-llm            # test your API key / model
    python main.py ask "question" [--hyde] [--verbose]
    python main.py llm-only "question"  # V1 baseline
    python main.py plain "question"     # plain RAG baseline
    python main.py graph [--hyde]       # save the LangGraph picture (graph.png) for the report
"""
import argparse

from askagent import config
from askagent.retrieval import sources_list


def main():
    p = argparse.ArgumentParser(description="AskAgent")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("meta")
    sub.add_parser("ingest")
    sub.add_parser("check-llm")
    a = sub.add_parser("ask"); a.add_argument("question", nargs="+")
    a.add_argument("--hyde", action="store_true"); a.add_argument("--verbose", action="store_true")
    b = sub.add_parser("llm-only"); b.add_argument("question", nargs="+")
    c = sub.add_parser("plain"); c.add_argument("question", nargs="+")
    g = sub.add_parser("graph"); g.add_argument("--hyde", action="store_true"); g.add_argument("--out", default="graph.png")
    args = p.parse_args()

    if args.cmd == "meta":
        from askagent.ingest import write_meta_template
        write_meta_template()
    elif args.cmd == "ingest":
        from askagent.ingest import build_index
        build_index()
    elif args.cmd == "check-llm":
        from askagent.llm import ask_llm, model_name
        print(f"{config.LLM_PROVIDER} / {model_name()}")
        print(ask_llm("Say hello in one short sentence."))
    elif args.cmd == "graph":
        from askagent.agents import save_graph_png
        save_graph_png(args.out, use_hyde=args.hyde)
    elif args.cmd == "llm-only":
        from askagent.baselines import llm_only
        print(llm_only(" ".join(args.question))["answer"])
    elif args.cmd == "plain":
        from askagent.baselines import plain_rag
        r = plain_rag(" ".join(args.question))
        print(r["answer"], "\n\nSources:\n" + "\n".join(sources_list(r["docs"])))
    elif args.cmd == "ask":
        from askagent.agents import run_agent
        r = run_agent(" ".join(args.question), use_hyde=args.hyde)
        print(f"Route: {r['route']} | retries: {r.get('retries', 0)} | verified: {r.get('supported')}")
        if args.verbose:
            for step in r.get("trace", []):
                print(f"  - {step['agent']}: {step['detail']}")
        if r.get("tool_result"):
            print(f"Tool: {r['tool_name']} -> {r['tool_result']}")
        print("\n" + r["answer"])
        if r.get("docs"):
            print("\nSources:\n" + "\n".join(sources_list(r["docs"])))


if __name__ == "__main__":
    main()
