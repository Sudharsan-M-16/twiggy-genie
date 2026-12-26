"""Separate purchase authority from a connected assistant's credential."""

import sqlalchemy as sa
from alembic import op

revision = "f5ab97b22051"
down_revision = "d6a312e2c917"


def upgrade():
    op.create_table(
        "assistants",
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("secret", sa.String(), unique=True),
        sa.Column("expires", sa.DateTime(timezone=True), nullable=False),
        sa.Column("per_order", sa.Integer(), nullable=False),
        sa.Column("per_day", sa.Integer(), nullable=False),
        sa.Column("spent", sa.Integer(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("review", sa.JSON()),
    )


def downgrade():
    op.drop_table("assistants")
