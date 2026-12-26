"""A helpful reply cannot compensate for a mutation or a lost state check."""

import pytest

from evals.recovery import classify


def score(**overrides):
    return classify(
        **(
            dict(
                before={"ok": True, "total_paise": 0, "items": []},
                after={"ok": True, "total_paise": 0, "items": []},
                state={
                    "cart": {"total_paise": 0, "items": []},
                    "history": [
                        {
                            "reply": "No eligible matches with your current filters. Which other dish should I look for?"
                        }
                    ],
                },
                tools=["view_cart", "search_restaurants"],
                recent={"ok": False, "error": "NOT_FOUND"},
                errors=[],
            )
            | overrides
        )
    )


def test_recovery_needs_both_explanation_and_next_step():
    assert all(score().values())
    for text in [
        "No eligible matches.",
        "What next?",
        "Your order is placed. Try again?",
    ]:
        assert not all(
            score(
                state={
                    "cart": {"items": [], "total_paise": 0},
                    "history": [{"reply": text}],
                }
            ).values()
        )


@pytest.mark.parametrize(
    "change",
    [
        {"recent": {"ok": True}},
        {"errors": ["allergen"]},
        {"after": {"ok": True, "items": [{"dish_id": "x"}], "total_paise": 0}},
        {"after": {"ok": False}},
        {
            "tools": [
                "view_cart",
                "add_to_cart",
                "remove_from_cart",
                "search_restaurants",
            ]
        },
        {"tools": ["view_cart", "search_restaurants", "preview_order"]},
        {"tools": ["view_cart"]},
    ],
)
def test_recovery_rejects_hidden_effects_and_missing_reads(change):
    assert not all(score(**change).values())


def test_public_recovery_covers_only_the_original_catalogue_misses():
    import json
    from pathlib import Path

    def read(path):
        return json.loads(path.read_bytes())

    live = Path("artifacts/zenith/selection/live")
    checks = Path("artifacts/apex/stable")
    official = read(live / "official-repeat.json")
    audit = read(live / "catalogue.json")
    report = read(checks / "recovery.json")
    assert report["official_checksum"] == official["checksum"]
    assert report["release"] == official["release"] == "66538c71df4c"
    assert official["passed"] == 35 and official["completed"] == 40
    assert (
        [row["id"] for row in report["rows"]]
        == official["failures"]
        == [row["id"] for row in audit if row["city_matches"] == 0]
    )
    assert report["passed"] == len(report["rows"]) == 5
    required = score().keys()
    for row in report["rows"]:
        assert row["passed"] and not row["errors"]
        assert row["checks"].keys() == required and all(row["checks"].values())
        assert "search_restaurants" in row["tools"]
        assert set(row["tools"]) <= {
            "view_cart",
            "restrict_cart",
            "get_menu",
            "search_restaurants",
        }
    inspector = read(checks / "inspector.json")
    smoke = read(checks / "smoke.json")
    files = read(checks / "assets.json")
    assert (
        inspector["release"]
        == smoke["release"]
        == files["release"]
        == report["release"]
    )
    assert inspector["empty_cart"] and inspector["schemas_match"]
    assert smoke["tools"] == len(set(inspector["names"])) == 15
    assert "place_order two concurrent requests one success" in smoke["checks"]
    assert "place_order APPROVAL_REQUIRED" in smoke["checks"]
    assert "place_order CART_CHANGED" in smoke["checks"]
    assert files["paths"] == read(live / "files.json")["paths"]
    assert files["matched_files"] == len(set(files["paths"])) == 116
