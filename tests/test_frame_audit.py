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


def test_recorded_frames_cover_the_same_catalogue_with_the_same_evaluator():
    import json
    from pathlib import Path

    from evals.frame_audit import FRAMES, digest

    root = Path("artifacts/diner/questions")
    control, selected = [
        json.loads((root / f"frames-{arm}.json").read_bytes())
        for arm in ("main", "question")
    ]
    for trial in (control, selected):
        assert trial["sha256"]["audit"] == digest("evals/frame_audit.py")
        assert (
            trial["sha256"]["catalogue"]
            == json.loads((root / "selected/official.json").read_bytes())["catalogue"][
                "dishes.csv"
            ]
        )
        assert trial["rows"] == 3000 and trial["unique"] == 230
        assert set(trial["frames"]) == set(FRAMES)
        for row in trial["frames"].values():
            assert row["total"] == row["cap"] == row["peanut"] == trial["unique"]
            assert 0 <= row["all"] <= min(row["name"], row["read"])
    assert {
        key
        for key in FRAMES
        if selected["frames"][key]["all"] > control["frames"][key]["all"]
    } == {"recommend", "availability", "shared"}
    assert {key for key in FRAMES if not selected["frames"][key]["all"]} == {
        "indirect",
        "spoken",
        "mixed",
    }
    assert all(
        selected["frames"][key]["all"] >= control["frames"][key]["all"]
        for key in FRAMES
    )
