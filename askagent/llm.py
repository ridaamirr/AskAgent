"""LLM access: provider switch, rate-limit retries, on-disk cache, and JSON structured output.

Structured output is done by prompting for JSON and validating with pydantic (works the same on
Groq / Gemini / Ollama, and retries with the validation error if the model returns bad JSON).
"""
import hashlib
import json
import os
import sqlite3
import time
from functools import lru_cache
from typing import Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError

from . import config

T = TypeVar("T", bound=BaseModel)
DEFAULT_MODELS = {"groq": "openai/gpt-oss-20b", "gemini": "gemini-2.5-flash", "ollama": "llama3.1:8b"}
_last_call = 0.0


def model_name(model: Optional[str] = None) -> str:
    return model or config.LLM_MODEL or DEFAULT_MODELS[config.LLM_PROVIDER]


@lru_cache(maxsize=8)
def get_llm(model: Optional[str] = None, json_mode: bool = False):
    provider, name = config.LLM_PROVIDER, model_name(model)
    print(name,provider)
    if provider == "groq":
      
        from langchain_groq import ChatGroq
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError("GROQ_API_KEY is missing (put it in .env, never in code).")
        return ChatGroq(model=name, api_key=key, temperature=0, max_retries=2)
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("GOOGLE_API_KEY is missing.")
        return ChatGoogleGenerativeAI(model=name, google_api_key=key, temperature=0)
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        kwargs = {"model": name, "temperature": 0,
                  "base_url": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                  # Ollama's default context window is small and silently truncates long prompts
                  "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "8192"))}
        if json_mode:
            kwargs["format"] = "json"    # forces valid JSON output (much more reliable on small models)
        return ChatOllama(**kwargs)
    raise ValueError(f"Unknown LLM_PROVIDER '{provider}' (use groq | gemini | ollama)")


def _to_text(content) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(parts).strip()
    return str(content).strip()


# ---- disk cache --------------------------------------------------------------
def _key(prompt: str, model: Optional[str]) -> str:
    return hashlib.sha256(f"{config.LLM_PROVIDER}|{model_name(model)}|{prompt}".encode()).hexdigest()


def _cache_get(key: str) -> Optional[str]:
    if not config.LLM_CACHE or not config.CACHE_PATH.exists():
        return None
    with sqlite3.connect(config.CACHE_PATH) as c:
        c.execute("CREATE TABLE IF NOT EXISTS cache (k TEXT PRIMARY KEY, v TEXT)")
        row = c.execute("SELECT v FROM cache WHERE k=?", (key,)).fetchone()
    return row[0] if row else None


def _cache_set(key: str, value: str):
    if not config.LLM_CACHE:
        return
    config.CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(config.CACHE_PATH) as c:
        c.execute("CREATE TABLE IF NOT EXISTS cache (k TEXT PRIMARY KEY, v TEXT)")
        c.execute("INSERT OR REPLACE INTO cache VALUES (?, ?)", (key, value))


# ---- raw call with rate-limit handling --------------------------------------
def _invoke(prompt: str, model: Optional[str] = None, json_mode: bool = False) -> str:
    global _last_call
    delay = 5.0
    for attempt in range(6):
        wait = config.LLM_MIN_INTERVAL - (time.time() - _last_call)
        if wait > 0:
            time.sleep(wait)
        try:
            resp = get_llm(model, json_mode).invoke(prompt)
            _last_call = time.time()
            return _to_text(resp.content)
        except Exception as e:  # noqa: BLE001
            msg = str(e).lower()
            transient = any(t in msg for t in ("429", "rate limit", "rate_limit", "quota",
                                               "resource_exhausted", "overloaded", "503"))
            if transient and attempt < 5:
                print(f"[llm] rate limited, sleeping {delay:.0f}s ...")
                time.sleep(delay)
                delay = min(delay * 2, 60)
                continue
            raise


def ask_llm(prompt: str, model: Optional[str] = None) -> str:
    key = _key(prompt, model)
    hit = _cache_get(key)
    if hit is not None:
        return hit
    out = _invoke(prompt, model)
    _cache_set(key, out)
    return out


def _extract_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("no JSON object found in model output")
    return json.loads(text[start:end + 1])


def ask_structured(prompt: str, schema: Type[T], model: Optional[str] = None, retries: int = 2) -> T:
    
    schema_json = json.dumps(schema.model_json_schema(), indent=2)
    full = (f"You are a structured-output assistant. Return ONLY one valid JSON object that follows this "
            f"JSON schema exactly (same field names and types, no extra text, no markdown):\n{schema_json}\n\n"
            f"Task:\n{prompt}\n\nReturn the JSON object now.")
    key = _key(full, model)
    hit = _cache_get(key)
    if hit is not None:
        
        try:
            return schema.model_validate(_extract_json(hit))
        except (ValidationError, ValueError):
            pass
    attempt_prompt, last_err = full, None
    for _ in range(retries + 1):
        
        raw = _invoke(attempt_prompt, model, json_mode=True)
        try:
            obj = schema.model_validate(_extract_json(raw))
            _cache_set(key, raw)          # only cache outputs that validated
            return obj
        except (ValidationError, ValueError) as e:
            last_err = e
            attempt_prompt = full + f"\n\nYour previous output was invalid ({str(e)[:300]}). Return ONLY valid JSON."
    raise ValueError(f"Structured output failed after {retries + 1} attempts: {last_err}")
