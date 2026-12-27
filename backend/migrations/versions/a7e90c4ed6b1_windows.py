"""Owner-selected hours and rolling spend supplement the IST daily cap."""

import sqlalchemy as sa
from alembic import op

revision = "a7e90c4ed6b1"
down_revision = "25a5d989163a"


def upgrade():
    op.add_column(
        "assistants",
        sa.Column("rolling", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column("assistants", sa.Column("start_at", sa.String(5)))
    op.add_column("assistants", sa.Column("end_at", sa.String(5)))
    op.create_check_constraint(
        "paired_order_hours",
        "assistants",
        "(start_at IS NULL AND end_at IS NULL) OR "
        "(start_at IS NOT NULL AND end_at IS NOT NULL AND start_at <> end_at "
        "AND start_at ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$' "
        "AND end_at ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$')",
    )


def downgrade():
    # An older server cannot apply these controls to outstanding grants.
    conn = op.get_bind()
    conn.execute(sa.text("LOCK TABLE assistants IN ACCESS EXCLUSIVE MODE"))
    if conn.scalar(
        sa.text(
            "SELECT EXISTS (SELECT 1 FROM assistants WHERE "
            "(rolling OR start_at IS NOT NULL) AND (secret IS NOT NULL OR oauth_code IS NOT NULL))"
        )
    ):
        raise RuntimeError("Revoke time-restricted assistant access before downgrading")
    op.drop_constraint("paired_order_hours", "assistants", type_="check")
    for field in ("end_at", "start_at", "rolling"):
        op.drop_column("assistants", field)
