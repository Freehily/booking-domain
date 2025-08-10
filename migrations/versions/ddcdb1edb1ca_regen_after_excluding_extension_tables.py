# inside migrations/versions/XXXX_create_unit_exception.py

import sqlalchemy as sa
from alembic import op
from sqlalchemy import inspect
from sqlalchemy.dialects.postgresql import UUID as PG_UUID


def upgrade():
    bind = op.get_bind()
    insp = inspect(bind)

    # Only create if it doesn't already exist
    if not insp.has_table("unit_exception"):
        op.create_table(
            "unit_exception",
            sa.Column("id", PG_UUID(as_uuid=True), primary_key=True),
            sa.Column(
                "business_unit_id",
                PG_UUID(as_uuid=True),
                sa.ForeignKey("business_unit.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("starts_at_local", sa.DateTime(timezone=False), nullable=False),
            sa.Column("ends_at_local", sa.DateTime(timezone=False), nullable=False),
            sa.Column("is_closed", sa.Boolean(), server_default=sa.text("true"), nullable=False),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=False,
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=False,
            ),
            sa.PrimaryKeyConstraint("id", name="pk_unit_exception"),
            sa.ForeignKeyConstraint(
                ["business_unit_id"],
                ["business_unit.id"],
                name="fk_unit_exception_business_unit_id_business_unit",
                ondelete="CASCADE",
            ),
        )
    # if you also create indexes/constraints, guard those similarly (use insp.get_indexes)


def downgrade():
    # Drop only if present, to be safe when rolling back
    bind = op.get_bind()
    insp = inspect(bind)
    if insp.has_table("unit_exception"):
        op.drop_table("unit_exception")
        op.drop_table("unit_exception")
