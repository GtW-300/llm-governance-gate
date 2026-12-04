import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def current_commit() -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def log_path() -> Path:
    return Path(os.getenv("LINEAGE_LOG", "logs/lineage.jsonl"))


def record(input_text: str, prompt: dict, model_config: dict, backend: str, output: dict) -> dict:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "input_sha256": sha256(input_text),   # a fingerprint, not the raw text
        "prompt_id": prompt["prompt_id"],
        "prompt_version": prompt["version"],
        "prompt_sha256": sha256(prompt["system"] + prompt["user_template"]),
        "model_id": model_config["model_id"],
        "backend": backend,
        "code_commit": current_commit(),
        "output": output,
    }
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry