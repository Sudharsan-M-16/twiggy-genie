import pytest


def test_public_origin_requires_a_single_secure_authority():
    from twiggy.origin import canonical_origin

    for unsafe in (
        "http://dining.example",
        "http://localhost.example:8000",
        "https://",
        "https://user@dining.example",
        "https://dining.example/mcp",
        "https://dining.example?key=value",
        "https://dining.example/#assistant",
        "https://dining.example:65536",
        "https://dining.example:0",
        "https://example.org\\@dining.example",
        "https://bad host",
        "https://food.example\n",
        "https://food.example%",
        "https://food.example//",
    ):
        with pytest.raises(ValueError):
            canonical_origin(unsafe)
    assert canonical_origin("https://Dining.Example:443/") == "https://dining.example"
    assert canonical_origin("https://192.0.2.17:8443") == "https://192.0.2.17:8443"
    assert canonical_origin("http://localhost:8000/") == "http://localhost:8000"
    assert canonical_origin("http://127.0.0.1:6274") == "http://127.0.0.1:6274"
