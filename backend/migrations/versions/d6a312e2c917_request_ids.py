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
    # Revocation does not make historical records disposable. Check under
    # the same PostgreSQL lock as DROP so no write can race the check.
    conn = op.get_bind()
    conn.execute(sa.text("LOCK TABLE cart_requests IN ACCESS EXCLUSIVE MODE"))
    if conn.scalar(sa.text("SELECT EXISTS (SELECT 1 FROM cart_requests)")):
        raise RuntimeError(
            "Refusing to discard populated cart_requests during rollback"
        )
    op.drop_table("cart_requests")
