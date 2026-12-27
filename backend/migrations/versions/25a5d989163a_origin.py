"""Keep the connection associated with each delegated placement."""

import sqlalchemy as sa
from alembic import op

revision = "25a5d989163a"
down_revision = "8836d8825473"


def upgrade():
    op.create_table(
        "assistant_orders",
        sa.Column(
            "order_id", sa.String(), sa.ForeignKey("orders.id"), primary_key=True
        ),
        sa.Column("client", sa.String(), nullable=False),
    )


def downgrade():
    op.drop_table("assistant_orders")
