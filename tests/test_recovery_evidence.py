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
