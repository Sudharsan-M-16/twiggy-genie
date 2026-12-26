"""Record successful add operations independently of the current basket."""

import sqlalchemy as sa
from alembic import op

revision = "d6a312e2c917"
down_revision = "ab130c93cb00"


def upgrade():
    op.create_table(
        "cart_requests",
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("key_hash", sa.String(), primary_key=True),
        sa.Column("payload_hash", sa.String(), nullable=False),
    )


def downgrade():
    op.drop_table("cart_requests")
