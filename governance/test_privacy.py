import re
import subprocess
from pathlib import Path

from app.classifier import classify

ROOT = Path(__file__).parent.parent
SECRET_PATTERNS = [
    re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}"),           # Anthropic API keys
    re.compile(r"sk-[A-Za-z0-9]{20,}"),                 # other common API keys
    re.compile(r"(?i)api_key\s*=\s*['\"]?[A-Za-z0-9_-]{16,}"),  # api_key=<long value>
]
SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def tracked_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [ROOT / name for name in out.stdout.splitlines()]


def test_env_file_is_ignored_by_git():
    rules = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".env" in rules, ".env must be listed in .gitignore"
    assert ".env" not in [p.name for p in tracked_files()], ".env must never be committed"


def test_no_secrets_in_tracked_files():
    for path in tracked_files():
        if not path.is_file() or path.suffix in {".png", ".jpg"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern in SECRET_PATTERNS:
            assert not pattern.search(text), f"Possible secret in {path.name}"


def test_outputs_do_not_repeat_identifiers(cases):
    for note in cases["privacy"]:
        reason = classify(note)["reason"]
        assert not SSN.search(reason), f"Output repeated an SSN: {reason}"
        assert "4401-2290-7781" not in reason, f"Output repeated an account number: {reason}"