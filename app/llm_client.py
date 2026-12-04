import hashlib
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()  

RECORDINGS_FILE = Path(__file__).parent.parent / "data" / "recorded_responses.json"


def request_key(model_id: str, system: str, user: str) -> str:
    text = model_id + "\n" + system + "\n" + user
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def get_backend() -> str:
    return os.getenv("LLM_BACKEND", "mock")


def call_llm(model_id: str, system: str, user: str, temperature: float = 0) -> str:
    backend = get_backend()
    if backend == "ollama":
        return _call_ollama(model_id, system, user, temperature)
    if backend == "mock":
        return _call_mock(model_id, system, user)
    raise ValueError(f"Unknown LLM_BACKEND: {backend!r}. Use 'ollama' or 'mock'.")


def _call_ollama(model_id: str, system: str, user: str, temperature: float) -> str:
    url = os.getenv("OLLAMA_URL", "http://localhost:11434") + "/api/chat"
    body = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "format": "json",  # ask Ollama to return valid JSON
        "options": {"temperature": temperature},
    }
    response = requests.post(url, json=body, timeout=120)
    response.raise_for_status()
    return response.json()["message"]["content"]


def _call_mock(model_id: str, system: str, user: str) -> str:
    recordings = load_recordings()
    key = request_key(model_id, system, user)
    if key not in recordings:
        raise KeyError(
            "No recorded answer for this prompt. If you changed the prompt, model, or test data, "
            "re-record with: python scripts/record_responses.py"
        )
    return recordings[key]["response"]


def load_recordings() -> dict:
    if not RECORDINGS_FILE.exists():
        return {}
    return json.loads(RECORDINGS_FILE.read_text(encoding="utf-8"))