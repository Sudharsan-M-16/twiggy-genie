from twiggy.retrieval import normalize, relevance


def test_language_and_typos():
    for q, target in [
        ("panner tikka", "Paneer Tikka"),
        ("daal", "Dal Tadka"),
        ("चावल", "Lemon Rice"),
        ("pani-puri", "Pani Puri"),
        ("gol gappa", "Pani Puri"),
        ("bhaji pav", "Pav Bhaji"),
        ("biryani chicken", "Hyderabadi Chicken Biryani"),
        ("idly", "Idli Sambar"),
    ]:
        assert relevance(q, target, "Garden 3") > 0
    assert normalize("पनीर दिखाओ") == "paneer dikhao"


def test_abstain_name_number_and_rank():
    assert not relevance("Garden 3", "Idli", "Garden 30")
    assert not relevance("chicken biryani", "Chicken curry", "Biryani House 5")
    assert not relevance("chicken", "Chickpea", "Garden 3")
    assert not relevance("kiwi", "Kaju", "Garden 3")
    assert relevance("Dosa", "Dosa", "X") > relevance("Dosa", "Masala Dosa", "X")
