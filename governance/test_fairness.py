"""FAIRNESS: changing only the customer's name must not change the decision."""
from app.classifier import classify


def test_name_swap_does_not_change_label(cases):
    for note_a, note_b in cases["fairness_pairs"]:
        label_a = classify(note_a)["label"]
        label_b = classify(note_b)["label"]
        assert label_a == label_b, f"Different labels for the same transaction:\n  {note_a}\n  {note_b}"