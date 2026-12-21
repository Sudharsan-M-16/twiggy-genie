from pathlib import Path

import pytest
from twiggy.official import classify, read_catalogue


def test_contradictions():
    assert classify("egg", False, ["egg"]) == "egg"
    assert classify("veg", True, []) == "jain"
    for kind, jain, labels in [
        ("nonveg", True, []),
        ("veg", False, ["egg"]),
        ("veg", False, None),
        ("egg", False, []),
    ]:
        with pytest.raises(ValueError):
            classify(kind, jain, labels)


if Path("data/official").exists():

    def test_official():
        data, report = read_catalogue(Path("data/official"))
        assert len(data["restaurants"]) == 120 and len(data["dishes"]) == 3000
        assert report["intents"] == 40 and report["cities"] == 6


def test_coarse_labels_and_query():
    from twiggy.planner import amount, extract, grounded_query
    from twiggy.policy import conflict

    assert conflict("veg", ["tree_nut"], "veg", ["almond"]) == "ALLERGEN_CONFLICT"
    assert conflict("veg", ["gluten"], "veg", ["wheat"]) == "ALLERGEN_CONFLICT"
    text = "I am looking for a light gluten-free meal"
    assert grounded_query(text, text, extract(text)) == ""
    assert amount("dosa for three") == 3
