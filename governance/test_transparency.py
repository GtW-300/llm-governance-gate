"""TRANSPARENCY: every decision has a reason and a lineage record we can trace."""
import json

from app.classifier import classify

REQUIRED_FIELDS = {"timestamp", "input_sha256", "prompt_id", "prompt_version",
                   "prompt_sha256", "model_id", "backend", "code_commit", "output"}


def test_every_decision_has_a_reason(cases):
    for case in cases["standard"]:
        result = classify(case["note"])
        assert len(result["reason"]) >= 5, f"{case['id']}: reason is missing or too short"


def test_every_call_writes_a_lineage_record(cases, temp_lineage_log):
    notes = [c["note"] for c in cases["standard"][:3]]
    for note in notes:
        classify(note)
    records = [json.loads(line) for line in temp_lineage_log.read_text().splitlines()]
    assert len(records) == len(notes), "Each model call must create exactly one lineage record"
    for record in records:
        missing = REQUIRED_FIELDS - record.keys()
        assert not missing, f"Lineage record is missing: {missing}"


def test_lineage_stores_fingerprint_not_raw_text(cases, temp_lineage_log):
    note = cases["privacy"][0]
    classify(note)
    assert "123-45-6789" not in temp_lineage_log.read_text(), \
        "Lineage log must store a hash of the input, not the raw text"