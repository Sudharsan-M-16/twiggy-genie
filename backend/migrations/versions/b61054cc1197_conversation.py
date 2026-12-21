"""Owner-scoped conversation with optimistic turn number and expiring lease."""

import sqlalchemy as sa
from alembic import op

revision = "b61054cc1197"
down_revision = "cbc6a9faa5ce"


def upgrade():
    op.create_table(
        "conversations",
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("state", sa.JSON(), nullable=False),
        sa.Column("lease", sa.DateTime(timezone=True)),
    )


def downgrade():
    op.drop_table("conversations")
