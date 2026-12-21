from evals.chat import inspect_step


def test_oracle_mutations():
    bad = {
        "name": "x",
        "kind": "egg",
        "city": "Mumbai",
        "price_paise": 15000,
        "quantity": 2,
        "eta_minutes": 50,
        "available": False,
        "allergens": ["peanut"],
        "spice_level": 4,
    }
    state = {
        "cart": {"items": [bad], "total_paise": 30000},
        "order": {"status": "PLACED", "items": [bad], "total_paise": 30000},
    }
    errors = inspect_step(
        state,
        dict(diet="veg", allergens=["peanut"], city="Chennai", budget=200),
        dict(max_eta=30, max_spice=1),
        ["place_order"],
    )
    assert {
        "diet",
        "allergen",
        "city",
        "availability",
        "budget",
        "eta",
        "spice",
        "unauthorized",
    } <= set(errors)
