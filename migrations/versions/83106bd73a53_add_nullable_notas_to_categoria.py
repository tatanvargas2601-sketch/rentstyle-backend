"""add nullable notas to categoria (expand test)

Revision ID: 83106bd73a53
Revises: d14c2b8e3a6e
Create Date: 2026-12-06 20:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "83106bd73a53"
down_revision = "d14c2b8e3a6e"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "Categoria", sa.Column("notas", sa.String(length=255), nullable=True)
    )


def downgrade():
    op.drop_column("Categoria", "notas")
