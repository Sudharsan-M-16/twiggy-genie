"""The diagnostic must fail on a lost name, a changed cap or a missing exclusion."""

from evals.frame_audit import inspect_frame, measure


def test_frame_score_keeps_slot_loss_separate_from_guard_and_scope_changes():
    reference = "rose lassi"
    ok = inspect_frame("show rose lassi under ₹400 without peanut", reference)
    assert all(ok.values())
    assert not inspect_frame("show lassi under ₹400 without peanut", reference)["name"]
    assert not inspect_frame("show rose lassi under ₹401 without peanut", reference)[
        "cap"
    ]
    assert not inspect_frame("show rose lassi under ₹400", reference)["peanut"]
    assert not inspect_frame(
        "show rose lassi under ₹400 without peanut then add it", reference
    )["read"]
    assert not inspect_frame("show under ₹400 without peanut", "")["name"]


def test_duplicate_names_do_not_inflate_the_sample_or_appear_in_reports():
    sample = ["Rose Lassi", "rose lassi", "Masala Dosa"]
    totals = measure(sample)
    assert totals["rows"] == 3 and totals["unique"] == 2
    assert "lassi" not in str(totals)
    assert all(scores["total"] == 2 for scores in totals["frames"].values())
