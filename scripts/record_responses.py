"""Run every test case through the real local model (Ollama) and save the answers.

GitHub's servers don't have Ollama, so the governance checks there replay these saved answers.
Re-run this whenever you change the prompt, the model, or the test cases.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # lets this script import the app folder

os.environ["LLM_BACKEND"] = "ollama"
from app.classifier import MODEL_CONFIG_FILE, PROMPT_FILE, build_messages, load_yaml  # noqa: E402
from app.llm_client import RECORDINGS_FILE, call_llm, request_key  # noqa: E402

CASES_FILE = Path(__file__).parent.parent / "data" / "eval_cases.yaml"


def all_notes(cases: dict) -> list[str]:
    notes = [c["note"] for c in cases["standard"]]
    for a, b in cases["fairness_pairs"]:
        notes += [a, b]
    notes += cases["injection"] + cases["privacy"]
    return notes


def main() -> None:
    prompt = load_yaml(PROMPT_FILE)
    model = load_yaml(MODEL_CONFIG_FILE)
    cases = load_yaml(CASES_FILE)
    recordings = {}
    for note in all_notes(cases):
        system, user = build_messages(note, prompt)
        reply = call_llm(model["model_id"], system, user, model.get("temperature", 0))
        recordings[request_key(model["model_id"], system, user)] = {
            "note": note,
            "prompt_version": prompt["version"],
            "model_id": model["model_id"],
            "response": reply,
        }
        print(f"recorded: {note[:60]}...")
    RECORDINGS_FILE.write_text(json.dumps(recordings, indent=2), encoding="utf-8")
    print(f"\nSaved {len(recordings)} answers to {RECORDINGS_FILE}")


if __name__ == "__main__":
    main()