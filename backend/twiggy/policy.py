import math
import re
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ORIGINS = {
    "Delhi": (28.6139, 77.209),
    "Hyderabad": (17.385, 78.4867),
    "Pune": (18.5204, 73.8567),
    "Chennai": (13.08, 80.27),
    "Bengaluru": (12.97, 77.59),
    "Mumbai": (19.08, 72.88),
}
ALIASES = {
    "new delhi": "Delhi",
    "blr": "Bengaluru",
    "hyd": "Hyderabad",
    "madras": "Chennai",
    "bangalore": "Bengaluru",
    "bombay": "Mumbai",
    **{c.lower(): c for c in ORIGINS},
}
Diet = Literal["veg", "jain", "eggetarian", "nonveg"]
KINDS = {
    "jain": {"jain"},
    "veg": {"veg", "jain"},
    "eggetarian": {"veg", "jain", "egg"},
    "nonveg": {"veg", "jain", "egg", "meat"},
}
Label = Annotated[str, Field(min_length=1, max_length=64)]
Money = Annotated[Decimal, Field(gt=0, le=1000000, decimal_places=2)]


def paise(value: Decimal) -> int:
    return int(value * 100)


def city(value: str) -> str:
    if value.strip().lower() not in ALIASES:
        raise ValueError(
            "Unsupported city. Choose Chennai, Bengaluru, Mumbai, Delhi, Hyderabad or Pune"
        )
    return ALIASES[value.strip().lower()]


TREE_NUTS = frozenset(
    {"cashew", "almond", "walnut", "pistachio", "hazelnut", "pecan", "macadamia"}
)


def allergens(values: list[str]) -> list[str]:
    aliases = {
        "peanuts": "peanut",
        "peanutoil": "peanut",
        "groundnutoil": "peanut",
        "peanutbutter": "peanut",
        "dairyproducts": "dairy",
        "milkproducts": "dairy",
        "milkprotein": "dairy",
        "whey": "dairy",
        "casein": "dairy",
        "eggwhite": "egg",
        "eggyolk": "egg",
        "groundnut": "peanut",
        "groundnuts": "peanut",
        "mungfali": "peanut",
        "moongphali": "peanut",
        "moongfali": "peanut",
        "milk": "dairy",
        "doodh": "dairy",
        "dahi": "dairy",
        "paneer": "dairy",
        "anda": "egg",
        "lactose": "dairy",
        "eggs": "egg",
        "soya": "soy",
        "treenuts": "treenut",
        "nuts": "nut",
        **{nut + "s": nut for nut in TREE_NUTS},
    }
    result = set()
    for value in values:
        value = re.sub(r"[()]", ",", value).strip(" ,")
        for part in re.split(r"[,;/|&]+", value):
            key = re.sub(r"[\s_-]+", "", part.casefold())
            if not key or not key.isalpha():
                raise ValueError("Invalid allergen")
            result.add(aliases.get(key, key))
    return sorted(result)


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Profile(Input):
    diet: Diet
    allergens: list[Label] = Field(max_length=32)
    city: Label
    budget: Money

    @field_validator("city")
    @classmethod
    def normalize(cls, v):
        return city(v)

    @field_validator("allergens")
    @classmethod
    def normalize_list(cls, v):
        return allergens(v)

    def stored(self):
        return self.model_dump(exclude={"budget"}) | dict(
            budget_paise=paise(self.budget)
        )


class Account(Profile):
    address: str = Field(min_length=3, max_length=300, pattern=r"\S")


def travel(name: str, lat: float, lon: float) -> int:
    a, b = map(math.radians, ORIGINS[name])
    x, y = map(math.radians, (lat, lon))
    h = (
        math.sin((x - a) / 2) ** 2
        + math.cos(x) * math.cos(a) * math.sin((y - b) / 2) ** 2
    )
    return math.ceil(2 * 6371 * math.asin(min(1, math.sqrt(h))) * 60 / 20)


def conflict(kind, labels, diet, excluded):
    if kind not in KINDS["nonveg"] or labels is None:
        return "SAFETY_METADATA_UNKNOWN"
    if kind not in KINDS[diet]:
        return "DIET_CONFLICT"
    # Re-normalize stored exclusions too. Older profiles can contain plural names.
    blocked = set(allergens(excluded))
    if "nut" in blocked:
        blocked.update(["peanut", "treenut"])
    if blocked.intersection(TREE_NUTS):
        blocked.add("treenut")
    if "wheat" in blocked:
        blocked.add("gluten")
    if "treenut" in blocked:
        blocked.update(TREE_NUTS)
    if "gluten" in blocked:
        blocked.add("wheat")
    if blocked.intersection({"peanut", "treenut"}):
        blocked.add("nut")
    if blocked.intersection(allergens(labels)):
        return "ALLERGEN_CONFLICT"
    return None
