"""Optional REST API for a future frontend.   pip install -r requirements-api.txt
Run:  uvicorn server:app --reload      then open http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from askagent.service import AskAgentService

app = FastAPI(title="AskAgent API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
service = AskAgentService()


class AskRequest(BaseModel):
    question: str
    use_hyde: bool = False


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(req: AskRequest):
    return service.answer(req.question, use_hyde=req.use_hyde)
