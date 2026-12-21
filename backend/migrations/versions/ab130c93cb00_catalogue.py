"""Preserve organizer fields alongside existing order snapshots."""

import sqlalchemy as sa
from alembic import op

revision = "ab130c93cb00"
down_revision = "9eb649de321c"


def upgrade():
    op.add_column("restaurants", sa.Column("open_hours", sa.String()))
    op.add_column("restaurants", sa.Column("price_band", sa.Integer()))
    op.add_column("dishes", sa.Column("dish_rating", sa.Float()))


def downgrade():
    op.drop_column("restaurants", "open_hours")
    op.drop_column("restaurants", "price_band")
    op.drop_column("dishes", "dish_rating")
