import json
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st
from twiggy.policy import Profile, allergens, conflict, paise, travel
from twiggy.seed import generate, load


def test_seed(tmp_path):
    data = generate()
    assert data == json.loads(Path("data/synthetic/demo.json").read_text())
    for key, value in [
        ("id", "r1-2"),
        ("restaurant_id", "missing"),
        ("kind", "plantish"),
        ("allergens", [""]),
    ]:
        bad = generate()
        bad["dishes"][0][key] = value
        path = tmp_path / "bad.json"
        path.write_text(json.dumps(bad))
        with pytest.raises(ValueError):
            load(path)


@given(st.integers(1, 100000000))
def test_money(n):
    p = Profile.model_validate(
        dict(city="Bangalore", allergens=[], diet="jain", budget=n / 100)
    )
    assert paise(p.budget) == n


@pytest.mark.parametrize(
    "diet,accepted", [("veg", 2), ("jain", 1), ("nonveg", 4), ("eggetarian", 3)]
)
def test_diet(diet, accepted):
    for i, k in enumerate(["jain", "veg", "egg", "meat"]):
        assert (conflict(k, [], diet, []) is None) == (i < accepted)
    assert conflict("veg", None, diet, [])


def test_policy():
    assert travel("Chennai", 13.09, 80.27) == 4
    assert (
        conflict("veg", ["peanut"], "veg", allergens(["milk, Ground-Nuts"]))
        == "ALLERGEN_CONFLICT"
    )


def test_related_allergens():
    for exclude, label in [
        ("nuts", "cashew"),
        ("gluten", "wheat"),
        ("tree nuts", "almonds"),
        ("Peanut oil", "peanuts"),
        ("dairy products", "milk"),
        ("peanut (groundnut)", "peanut"),
    ]:
        assert (
            conflict("veg", [label], "veg", allergens([exclude])) == "ALLERGEN_CONFLICT"
        )
    with pytest.raises(ValueError):
        allergens(["123"])


@pytest.mark.parametrize("label", ["", " ", "()"])
def test_empty_labels(label):
    with pytest.raises(ValueError):
        allergens([label])


def test_csv(tmp_path):
    import csv

    for key, rows in generate().items():
        with (tmp_path / (key + ".csv")).open("w") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                if "allergens" in row:
                    row["allergens"] = json.dumps(row["allergens"])
                writer.writerow(row)
    data, _ = load(tmp_path)
    assert len(data["dishes"]) == 102
    assert data["dishes"][1]["allergens"] == ["peanut"]
