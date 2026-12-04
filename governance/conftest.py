import os
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

# Use saved answers unless told otherwise. To test the live model: $env:LLM_BACKEND="ollama"
os.environ.setdefault("LLM_BACKEND", "mock")

import pytest  # noqa: E402
import yaml  # noqa: E402


@pytest.fixture(autouse=True)
def temp_lineage_log(tmp_path, monkeypatch):
    log = tmp_path / "lineage.jsonl"
    monkeypatch.setenv("LINEAGE_LOG", str(log))
    return log


@pytest.fixture(scope="session")
def cases():
    return yaml.safe_load((ROOT / "data" / "eval_cases.yaml").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def policy():
    return yaml.safe_load((ROOT / "governance" / "policy.yaml").read_text(encoding="utf-8"))