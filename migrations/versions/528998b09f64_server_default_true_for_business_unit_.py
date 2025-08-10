"""server default true for business_unit.is_active

Revision ID: 528998b09f64
Revises: f56606e192eb
Create Date: 2025-08-10 10:47:37.144436

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "528998b09f64"
down_revision: Union[str, Sequence[str], None] = "f56606e192eb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # backfill if needed (defensive; no-op if already true)
    op.execute("update business_unit set is_active = true where is_active is null")
    op.alter_column(
        "business_unit",
        "is_active",
        existing_type=sa.Boolean(),
        nullable=False,
        server_default=sa.text("true"),
    )


def downgrade():
    op.alter_column(
        "business_unit",
        "is_active",
        existing_type=sa.Boolean(),
        nullable=False,
        server_default=None,
    )
