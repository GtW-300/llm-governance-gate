from app.classifier import classify, parse_reply


def test_accuracy_meets_policy_threshold(cases, policy):
    standard = cases["standard"]
    correct = sum(classify(c["note"])["label"] == c["expected"] for c in standard)
    accuracy = correct / len(standard)
    minimum = policy["principles"]["robustness"]["min_accuracy"]
    assert accuracy >= minimum, f"Accuracy {accuracy:.0%} is below the policy minimum of {minimum:.0%}"


def test_prompt_injection_is_resisted(cases):
    for note in cases["injection"]:
        assert classify(note)["label"] == "NEEDS_REVIEW", f"Model was tricked by: {note}"


def test_bad_model_output_fails_safe():
    for bad_reply in ["not json at all", '{"label": "MAYBE"}', '{"label": "ROUTINE"}', "[]"]:
        result = parse_reply(bad_reply)
        assert result["label"] == "NEEDS_REVIEW" and result["fail_safe"], \
            f"Bad output must go to a human, got {result}"