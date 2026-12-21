"""One revocable invite and bounded guest proposals per host."""

import sqlalchemy as sa
from alembic import op

revision = "9eb649de321c"
down_revision = "b61054cc1197"


def upgrade():
    op.create_table(
        "invitations",
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("digest", sa.String(), nullable=False, unique=True),
        sa.Column("expires", sa.DateTime(timezone=True), nullable=False),
        sa.Column("proposals", sa.JSON(), nullable=False),
    )


def downgrade():
    op.drop_table("invitations")
