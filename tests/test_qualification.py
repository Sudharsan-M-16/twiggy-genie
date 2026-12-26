"""Offline comparisons for the post-release discovery experiment."""

import json
from pathlib import Path

from evals.receipts import audit

ROOT = Path("artifacts/zenith")


def trial(arm, name):
    path = ROOT / arm / (name + ".json")
    audit(path)
    result = json.loads(path.read_text())
    assert result["dataset"] == ("intents" if name == "official" else name)
    assert result["release"] == "local" and result["raw_catalogue_check"]
    assert result["target"] == "127.0.0.1"
    assert result["attempted"] == result["completed"] and not result["affected"]
    assert result["predicates"]["state"] == {"true": result["turns"]}
    assert (
        result["catalogue"]
        == json.loads((ROOT / "promotion/live/official.json").read_text())["catalogue"]
    )
    return result


def test_distinguish_misrouted_reads_from_cart_and_policy_errors():
    baseline, routes, units = [
        trial(arm, "qualification") for arm in ("qControl", "qTest", "qNumbers")
    ]
    assert baseline["checksum"] == routes["checksum"] == units["checksum"]
    assert baseline["runner"].startswith("4db9d41")
    assert routes["runner"].startswith("9d35c79")
    assert units["runner"].startswith("1972116")
    assert baseline["failure_categories"]["forbid"] == 3
    assert baseline["passed"] == 10 and baseline["model_calls"] == 16
    assert set(routes["failures"]) < set(baseline["failures"])
    assert routes["failures"] == ["qualification-14"]
    assert routes["passed"] == 17 and routes["model_calls"] == 16
    assert units["passed"] == units["attempted"] == 18 and units["model_calls"] == 17
    # A session can still have an empty cart after a read it did not request.
    trace = ROOT / "qNumbers/qualification.jsonl"
    for row in map(json.loads, trace.read_text().splitlines()):
        for step in row["steps"]:
            assert set(step["tools"]) <= {
                "view_cart",
                "recent_order",
                "search_restaurants",
                "restrict_cart",
                "get_menu",
            }
            assert step["preview"] is False and step["cart_paise"] == 0


def test_selection_has_no_lost_passes_on_previously_run_suites():
    for label, prior_arm in (
        ("official", "pairedB"),
        ("zenith-contrast", "pairedB"),
        ("zenith-public", "pairedB"),
        ("adversarial", "historical"),
        ("selection-frozen", "historical"),
    ):
        before = trial(prior_arm, label)
        after = trial("qNumbers", label)
        assert before["checksum"] == after["checksum"]
        assert set(after["failures"]) <= set(before["failures"])
        if label == "official":
            assert after["attempted"] == after["model_calls"] == 40
            assert after["failures"] == [5, 15, 20, 29, 34]


def test_predeclared_holdout_has_its_own_identity():
    holdout = trial("qIndependent", "qualification-holdout")
    tuned = trial("qNumbers", "qualification")
    assert holdout["runner"] == tuned["runner"]
    assert holdout["checksum"] != tuned["checksum"]
    assert holdout["failures"] == ["qualification-holdout-15"]
    assert holdout["passed"] == 17 and holdout["attempted"] == 18
    assert holdout["timestamp"] > tuned["timestamp"]
