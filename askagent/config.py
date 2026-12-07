"""All settings in one place. Override with environment variables or a .env file (never commit keys)."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
PDF_DIR = DATA_DIR / "pdfs"
META_CSV = PDF_DIR / "metadata.csv"            # columns: filename,title,source,date
INDEX_DIR = DATA_DIR / "faiss_index"
TESTS_PATH = DATA_DIR / "tests.json"
CACHE_PATH = DATA_DIR / "llm_cache.sqlite"
RESULTS_DIR = ROOT / "results"

# ---- LLM (free options: groq | gemini | ollama) ------------------------------
# = os.getenv("LLM_PROVIDER", "").lower()
LLM_PROVIDER = "groq"
LLM_MODEL = os.getenv("LLM_MODEL", "")          # empty -> provider default (see llm.py)
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "")      # optional: a different model for the LLM judge
LLM_CACHE = os.getenv("LLM_CACHE", "1") == "1"  # cache identical prompts on disk (saves free quota)
LLM_MIN_INTERVAL = float(os.getenv("LLM_MIN_INTERVAL", "0"))  # seconds between calls (rate limits)
INSTITUTION = os.getenv("INSTITUTION", "the university")

# ---- RAG ---------------------------------------------------------------------
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_TOKENS = 250      # MiniLM truncates at 256 word-pieces, so ~250 is the practical "~300 token" size
CHUNK_OVERLAP = 40
TOP_K = 3               # first attempt; grows by 1 per verifier retry (cap MAX_K)
MAX_K = 5
MAX_RETRIES = 2         # verifier -> retrieval loops (assignment: at most 2)

NOT_FOUND = "I could not find this in the provided documents."
