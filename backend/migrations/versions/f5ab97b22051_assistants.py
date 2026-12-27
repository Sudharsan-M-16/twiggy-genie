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
    # Revocation does not make historical records disposable. Check under
    # the same PostgreSQL lock as DROP so no write can race the check.
    conn = op.get_bind()
    conn.execute(sa.text("LOCK TABLE assistants IN ACCESS EXCLUSIVE MODE"))
    if conn.scalar(sa.text("SELECT EXISTS (SELECT 1 FROM assistants)")):
        raise RuntimeError("Refusing to discard populated assistants during rollback")
    op.drop_table("assistants")
