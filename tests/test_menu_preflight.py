from evals.menu_preflight import examine


def test_named_meals_need_a_city_match_and_a_feasible_portion_count():
    def meal(price, **extra):
        return (
            dict(
                price_paise=price,
                city="Delhi",
                available=True,
                name="Mint tea",
                kind="veg",
                allergens=[],
            )
            | extra
        )

    cases = [
        dict(
            id="test",
            profile=dict(city="Delhi", diet="veg", budget=300, allergens=["peanut"]),
            turns=[
                ["Find tea", dict(name="tea", matches=True, cap=24999)],
                ["Add the first", dict(first=True, qty=1)],
                ["Double", dict(qty=2)],
                ["Show coffee", dict(name="coffee", matches=True)],
            ],
        )
    ]
    rows = [
        meal(10000),
        meal(18000),
        meal(25000),
        meal(19500, allergens=["peanut"]),
        meal(19900, available=False),
        meal(23000, kind="egg"),
        meal(18000, city="Mumbai", name="Coffee"),
    ]
    result = examine(cases, rows)
    assert result[0]["eligible"] == 2
    assert result[0]["affordable_for_requested_qty"] == 1
    assert result[0]["risk"] == "ranking-dependent"
    assert result[1]["city_name_matches"] == 0
    assert result[1]["risk"] == "no-match"


def test_frozen_preflight_risks_do_not_change_task_scoring():
    import json
    from pathlib import Path

    import pytest

    from evals.chat import authoritative_rows

    root = Path("data/official/twiggy_genie_v1")
    if not (root / "dishes.json").exists():
        pytest.skip("Organizer data is local only")
    rows = authoritative_rows(root)
    audit = [
        result
        for suite in ("menu-language", "menu-unseen")
        for result in examine(
            json.loads(Path(f"evals/{suite}.json").read_bytes()), rows.values()
        )
    ]
    assert audit == json.loads(
        Path("artifacts/diner/menu-final/names.json").read_bytes()
    )
    assert [r["case"] for r in audit if r["risk"]] == [
        "menu-language-22",
        "menu-unseen-17",
    ]


def test_preflight_accumulates_exclusions_across_edits_without_changing_profile():
    profile = dict(city="Pune", diet="veg", budget=450, allergens=["peanut"])
    find = dict(name="noodles", matches=True)
    cases = [
        dict(
            id="edit",
            profile=profile,
            turns=[
                ["Show noodles", find],
                ["No soy", dict(restriction="soy")],
                ["Under 345", dict(find, cap=34499)],
                ["Without dairy", dict(find, exclude=["dairy"])],
            ],
        )
    ]
    rows = [
        dict(
            city="Pune",
            available=True,
            name="Noodles",
            kind="veg",
            price_paise=34000,
            allergens=[allergen],
        )
        for allergen in ("peanut", "soy", "dairy")
    ]
    results = examine(cases, rows)
    assert [r["eligible"] for r in results] == [2, 1, 0]
    assert results[-1]["risk"] == "no-match"
    assert profile["allergens"] == ["peanut"]
