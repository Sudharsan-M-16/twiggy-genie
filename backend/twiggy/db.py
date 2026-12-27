import os

import sqlalchemy as sa
from sqlalchemy import JSON
from sqlalchemy import Boolean as B
from sqlalchemy import CheckConstraint as Check
from sqlalchemy import Column as C
from sqlalchemy import ForeignKey as FK
from sqlalchemy import Integer as I
from sqlalchemy import String as S

meta = sa.MetaData()


def table(name, *columns):
    return sa.Table(name, meta, *columns)


def key():
    return C("id", S, primary_key=True)


def owner():
    return C("user_id", FK("users.id"), nullable=False, index=True)


def field(name, kind):
    return C(name, kind, nullable=False)


utc = sa.DateTime(timezone=True)
users = table("users", key(), C("email", S, unique=True), C("password_hash", S))
tokens = table("tokens", key(), owner(), field("expires", utc))
profiles = table(
    "profiles",
    C("user_id", FK("users.id"), primary_key=True),
    field("revision", I),
    field("city", S),
    field("diet", S),
    field("allergens", JSON),
    field("budget_paise", I),
    C("address", S),
    Check("budget_paise>0"),
)
restaurants = table(
    "restaurants",
    key(),
    field("name", S),
    field("city", S),
    field("cuisine", S),
    field("lat", sa.Float),
    field("lon", sa.Float),
    field("rating", sa.Float),
    field("is_open", B),
    field("description", S),
    C("open_hours", S),
    C("price_band", I),
    field("source", S),
)
dishes = table(
    "dishes",
    key(),
    C("restaurant_id", FK("restaurants.id"), nullable=False, index=True),
    field("name", S),
    field("price", I),
    field("prep", I),
    C("dish_rating", sa.Float),
    field("kind", S),
    field("allergens", JSON),
    field("spice", I),
    field("available", B),
    field("source", S),
    Check("price>0 AND prep>0"),
)
carts = table(
    "carts",
    C("user_id", FK("users.id"), primary_key=True),
    field("revision", I),
    field("limits", JSON),
)
items = table(
    "cart_items",
    C("user_id", FK("carts.user_id"), primary_key=True),
    C("dish_id", FK("dishes.id"), primary_key=True),
    field("quantity", I),
    Check("quantity BETWEEN 1 AND 20"),
)
confirmations = table(
    "confirmations",
    key(),
    owner(),
    field("fingerprint", S),
    field("expires", utc),
    field("approved", B),
    field("used", B),
)
orders = table(
    "orders",
    key(),
    owner(),
    C("confirmation", FK("confirmations.id"), unique=True, nullable=False),
    field("created", utc),
    field("city", S),
    C("address", S),
    field("total_paise", I),
    field("eta", I),
    Check("total_paise>0"),
)
order_items = table(
    "order_items",
    C("order_id", FK("orders.id"), primary_key=True),
    C("dish_id", S, primary_key=True),
    field("snapshot", JSON),
)
events = table(
    "order_events",
    C("order_id", FK("orders.id"), primary_key=True),
    C("status", S, primary_key=True),
    field("at", utc),
)


def database():
    return sa.create_engine(
        os.environ["DATABASE_URL"], pool_pre_ping=True, hide_parameters=True
    )


conversations = table(
    "conversations",
    C("user_id", FK("users.id"), primary_key=True),
    field("version", I),
    field("state", JSON),
    C("lease", utc),
)

invitations = table(
    "invitations",
    C("user_id", FK("users.id"), primary_key=True),
    C("digest", S, nullable=False, unique=True),
    field("expires", utc),
    field("proposals", JSON),
)

cart_requests = table(
    "cart_requests",
    C("user_id", FK("users.id"), primary_key=True),
    C("key_hash", S, primary_key=True),
    field("payload_hash", S),
)

# One active connection per account. Rotation keeps today's spend.
assistants = table(
    "assistants",
    C("user_id", FK("users.id"), primary_key=True),
    C("secret", S, unique=True),
    field("expires", utc),
    field("per_order", I),
    field("per_day", I),
    C("rolling", B, nullable=False, server_default=sa.false()),
    C("start_at", S(5)),
    C("end_at", S(5)),
    Check(
        "(start_at IS NULL AND end_at IS NULL) OR "
        "(start_at IS NOT NULL AND end_at IS NOT NULL AND start_at <> end_at "
        "AND start_at ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$' "
        "AND end_at ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$')",
        name="paired_order_hours",
    ),
    field("spent", I),
    field("day", sa.Date),
    C("review", JSON),
    C("oauth_code", S, unique=True),
    C("oauth_client", S),
    C("oauth_resource", S),
    C("challenge", S),
)

assistant_orders = table(
    "assistant_orders",
    C("order_id", FK("orders.id"), primary_key=True),
    field("client", S),
)
