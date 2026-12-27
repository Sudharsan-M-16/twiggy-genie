from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field

from .policy import Diet, Input, Label, Money

Quantity = Annotated[int, Field(strict=True, ge=1, le=20)]
Spice = Annotated[int, Field(strict=True, ge=0, le=5)]


class Limits(Input):
    max_price: Money | None = Field(
        None, description="Inclusive INR cap for the complete cart"
    )
    diet: Diet | None = None
    veg: bool = Field(False, strict=True)
    allergens_to_exclude: list[Label] = Field(default_factory=list, max_length=32)
    max_eta_minutes: int | None = Field(None, strict=True, gt=0, le=1440)
    max_spice: Spice | None = None


class Search(Limits):
    cuisine: Label | None = None
    city: Label | None = None
    query: Label | None = None
    min_rating: float = Field(0, strict=True, ge=0, le=5)
    spice_level: Spice | None = None
    offset: int = Field(0, strict=True, ge=0, le=100000)
    limit: int = Field(12, strict=True, ge=1, le=40)


class Menu(Search):
    limit: int = Field(40, strict=True, ge=1, le=40)
    restaurant_id: Label


class RevisionCheck(Input):
    expected_revision: int | None = Field(
        None,
        strict=True,
        ge=0,
        description="Revision from view_cart. Reject a stale edit with CART_CONFLICT.",
    )


class Item(RevisionCheck):
    dish_id: Label


class Add(Limits):
    request_id: str | None = Field(
        None,
        min_length=1,
        max_length=64,
        pattern=r"^[a-zA-Z0-9._:-]+$",
        description="Unique per user and add. Reuse for the same retry to read the current cart. Changed arguments return REQUEST_CONFLICT.",
    )
    dish_id: Label
    quantity: Quantity = 1


class Update(Item):
    quantity: Quantity


class Swap(Item):
    new_dish_id: Label


class Confirm(Input):
    confirmation_id: Label


class Approve(Confirm):
    total_paise: int = Field(strict=True, gt=200000)


class Track(Input):
    order_id: Label


class Line(Input):
    dish_id: str
    restaurant_id: str
    restaurant: str
    name: str
    cuisine: str
    city: str
    rating: float
    kind: str
    allergens: list[str] | None
    price_paise: int
    quantity: int
    prep_minutes: int
    eta_minutes: int
    spice_level: int
    available: bool


class Event(Input):
    status: str
    at: datetime


class Result(Input):
    ok: bool = True
    error: str | None = None
    currency: Literal["INR"] = "INR"
    items: list[Line] = Field(default_factory=list)
    total_paise: int | None = None
    eta_minutes: int | None = None
    revision: int | None = None
    budget_paise: int | None = None
    confirmation_id: str | None = None
    expires_at: datetime | None = None
    approval_required: bool = False
    order_id: str | None = None
    status: str | None = None
    timeline: list[Event] = Field(default_factory=list)
    next_offset: int | None = None
    message: str | None = None


TOOLS: dict[str, tuple[type[Input], str]] = {
    "search_restaurants": (
        Search,
        "Find eligible dishes ranked by restaurant rating then ETA. Filters apply to discovery only. Pass active limits again when adding.",
    ),
    "get_menu": (Menu, "Eligible dishes for a restaurant. Prices returned in paise."),
    "add_to_cart": (
        Add,
        "Add quantity. Include active limits to bind them to this cart through checkout.",
    ),
    "recent_order": (
        Input,
        "Most recent owned simulated order, for tracking or rechecking a usual dish.",
    ),
    "restrict_cart": (
        Limits,
        "Tighten constraints, even for an empty cart. Existing incompatible items stay blocked until removed.",
    ),
    "view_cart": (Input, "Read current cart and eligibility."),
    "update_cart_item": (
        Update,
        "Set an absolute quantity (1–20). For relative edits read view_cart first and send expected_revision. Refresh on conflict.",
    ),
    "remove_from_cart": (
        Item,
        "Remove one line. Send the view_cart revision as expected_revision to protect concurrent changes.",
    ),
    "replace_cart_item": (
        Swap,
        "Swap one line atomically keeping quantity. Pass expected_revision from view_cart.",
    ),
    "clear_cart": (
        RevisionCheck,
        "Empty cart and reset its extra limits only with user permission. Bind expected_revision to the displayed cart.",
    ),
    "preview_order": (
        Input,
        "Show this exact preview to the user and ask for approval. Expires in five minutes.",
    ),
    "approve_high_value": (
        Approve,
        "Only after separate extra consent above INR 2000, echo preview total in paise.",
    ),
    "place_order": (
        Confirm,
        "Place a simulated order only after explicit user consent for this preview.",
    ),
    "track_order": (Track, "Read simulated order timeline."),
    "cancel_order": (Track, "Cancel on request before dispatch."),
}
