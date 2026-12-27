"""Pending single-use OAuth exchange bound to the existing assistant grant."""

import sqlalchemy as sa
from alembic import op

revision = "8836d8825473"
down_revision = "f5ab97b22051"


def upgrade():
    op.add_column("assistants", sa.Column("oauth_code", sa.String(), unique=True))
    op.add_column("assistants", sa.Column("oauth_client", sa.String()))
    op.add_column("assistants", sa.Column("oauth_resource", sa.String()))
    op.add_column("assistants", sa.Column("challenge", sa.String()))


def downgrade():
    for field in ("challenge", "oauth_resource", "oauth_client", "oauth_code"):
        op.drop_column("assistants", field)
