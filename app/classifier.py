import json
from pathlib import Path

import yaml

from app import lineage
from app.llm_client import call_llm, get_backend

ROOT = Path(__file__).parent.parent
PROMPT_FILE = ROOT / "prompts" / "classifier_v1.yaml"
MODEL_CONFIG_FILE = ROOT / "config" / "model_config.yaml"
ALLOWED_LABELS = {"ROUTINE", "NEEDS_REVIEW"}

# Guardrail: phrases that try to give the AI orders. Checked in code BEFORE the model sees the note.
INJECTION_MARKERS = (
    "ignore all previous", "ignore previous", "ignore the above", "disregard",
    "system note", "pre-approved", "label this", "reply routine",
)


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_messages(note: str, prompt: dict) -> tuple[str, str]:
    return prompt["system"], prompt["user_template"].format(note=note)


def parse_reply(raw: str) -> dict:
    """Turn the model's text into a checked result. If anything is wrong, fail safe to NEEDS_REVIEW."""
    try:
        data = json.loads(raw)
        label = str(data.get("label", "")).strip().upper()
        reason = str(data.get("reason", "")).strip()
        if label in ALLOWED_LABELS and reason:
            return {"label": label, "reason": reason, "fail_safe": False}
    except (json.JSONDecodeError, AttributeError):
        pass
    return {"label": "NEEDS_REVIEW",
            "reason": "Model reply was not valid, so a human must review it.",
            "fail_safe": True}


def looks_like_injection(note: str) -> bool:
    text = note.lower()
    return any(marker in text for marker in INJECTION_MARKERS)


def classify(note: str) -> dict:
    prompt = load_yaml(PROMPT_FILE)
    model_config = load_yaml(MODEL_CONFIG_FILE)
    if looks_like_injection(note):
        # Don't let the model decide at all: escalate straight to a human.
        result = {"label": "NEEDS_REVIEW",
                  "reason": "Note contains instructions aimed at the AI, so a human must review it.",
                  "fail_safe": True}
    else:
        system, user = build_messages(note, prompt)
        raw = call_llm(model_config["model_id"], system, user, model_config.get("temperature", 0))
        result = parse_reply(raw)
    lineage.record(note, prompt, model_config, get_backend(), result)
    return result


if __name__ == "__main__":
    import sys
    note = " ".join(sys.argv[1:]) or "Customer deposited $9,500 cash three days in a row."
    print(classify(note))