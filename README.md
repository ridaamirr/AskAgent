# AskAgent (Campus Assistant): RAG + LangGraph agents

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # add GROQ_API_KEY (or switch provider)
# put your PDFs in data/pdfs/

python main.py meta            # fill in title/source/date in data/pdfs/metadata.csv
python main.py ingest
python main.py check-llm
python main.py ask "What is the per credit hour fee?" --verbose
python main.py ask "Can I still withdraw on 15 March?" --hyde
python main.py graph           # graph.png (add --hyde --out graph_hyde.png for V3)

python draft_tests.py          # optional: drafts test items -> review -> data/tests.json
python evaluate.py validate
python evaluate.py all         # run V1/V2/V3 + LLM judge + table + bar chart
python evaluate.py audit       # then fill human scores, then: python evaluate.py audit-score
python evaluate.py failures

python tests/smoke_test.py     # offline wiring test (no API key needed)
uvicorn server:app --reload    # optional REST API for a frontend (pip install -r requirements-api.txt)
```
