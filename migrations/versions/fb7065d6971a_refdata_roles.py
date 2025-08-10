"""refdata: roles

Revision ID: fb7065d6971a
Revises: 991e16116af0
Create Date: 2025-08-10 21:49:25.137972

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from booking_system.domain.roles import APP_ROLES, EMPLOYEE_ROLES

# revision identifiers, used by Alembic.
revision: str = "fb7065d6971a"
down_revision: Union[str, Sequence[str], None] = "991e16116af0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _upsert(table, rows, key_col):
    if not rows:
        return
    cols = list(rows[0].keys())
    t = sa.table(table, *[sa.column(c) for c in cols])
    insert = postgresql.insert(t).values(rows)
    update_cols = {c: insert.excluded[c] for c in cols if c != key_col}
    stmt = insert.on_conflict_do_update(index_elements=[sa.text(key_col)], set_=update_cols)
    op.execute(stmt)


def upgrade():
    _upsert("app_role", APP_ROLES, "role_key")
    _upsert("employee_role", EMPLOYEE_ROLES, "role_key")


def downgrade():
    # usually leave reference rows in place; no-op
    pass
