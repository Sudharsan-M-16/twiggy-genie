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
    # Revocation does not make historical records disposable. Check under
    # the same PostgreSQL lock as DROP so no write can race the check.
    conn = op.get_bind()
    conn.execute(sa.text("LOCK TABLE assistant_orders IN ACCESS EXCLUSIVE MODE"))
    if conn.scalar(sa.text("SELECT EXISTS (SELECT 1 FROM assistant_orders)")):
        raise RuntimeError(
            "Refusing to discard populated assistant_orders during rollback"
        )
    op.drop_table("assistant_orders")
