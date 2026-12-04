import re

from app.classifier import MODEL_CONFIG_FILE, PROMPT_FILE, load_yaml

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")  # version numbers like 1.0.0


def test_prompt_has_owner_version_and_changelog():
    prompt = load_yaml(PROMPT_FILE)
    assert prompt.get("owner"), "Prompt must name an owner"
    assert SEMVER.match(str(prompt.get("version", ""))), "Prompt needs a version like 1.0.0"
    assert prompt.get("changelog"), "Prompt must have a changelog"


def test_current_prompt_version_is_in_changelog():
    prompt = load_yaml(PROMPT_FILE)
    assert any(str(line).startswith(prompt["version"]) for line in prompt["changelog"]), \
        "Change version? Add a changelog line for it"


def test_model_is_pinned_and_approved():
    config = load_yaml(MODEL_CONFIG_FILE)
    model_id = config.get("model_id", "")
    assert ":" in model_id and not model_id.endswith(":latest"), \
        "Model must be pinned to an exact tag, e.g. llama3.2:3b"
    assert config.get("approved_by"), "A named person must approve the model"
    assert config.get("intended_use"), "Model must state its intended use"