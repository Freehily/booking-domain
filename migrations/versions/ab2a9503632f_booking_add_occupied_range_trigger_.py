"""booking: add occupied_range + trigger + exclusion

Revision ID: ab2a9503632f
Revises: fb7065d6971a
Create Date: 2025-08-10 21:53:36.501370

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "ab2a9503632f"
down_revision: Union[str, Sequence[str], None] = "fb7065d6971a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # 1) add the column first (nullable so we can backfill safely)
    op.add_column(
        "booking",
        sa.Column("occupied_range", postgresql.TSTZRANGE(), nullable=True),
    )

    # 2) (re)create the trigger function that sets occupied_range
    op.execute(
        """
    CREATE OR REPLACE FUNCTION booking_set_occupied_range() RETURNS trigger AS $$
    BEGIN
        NEW.occupied_range :=
            tstzrange(
                NEW.starts_at_utc - (NEW.buffer_before::int * interval '1 minute'),
                NEW.ends_at_utc   + (NEW.buffer_after::int  * interval '1 minute'),
                '[)'
            );
        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;
    """
    )

    # 3) ensure trigger exists
    op.execute(
        """
    DO $$
    BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger WHERE tgname = 'booking_set_occupied_range_trg'
        ) THEN
            CREATE TRIGGER booking_set_occupied_range_trg
            BEFORE INSERT OR UPDATE OF starts_at_utc, ends_at_utc, buffer_before, buffer_after
            ON booking
            FOR EACH ROW
            EXECUTE FUNCTION booking_set_occupied_range();
        END IF;
    END$$;
    """
    )

    # 4) backfill existing rows (if any)
    op.execute(
        """
    UPDATE booking
    SET occupied_range = tstzrange(
        starts_at_utc - (buffer_before::int * interval '1 minute'),
        ends_at_utc   + (buffer_after::int  * interval '1 minute'),
        '[)'
    )
    WHERE occupied_range IS NULL;
    """
    )

    # 5) enforce NOT NULL now that values exist or will be set by trigger
    op.alter_column("booking", "occupied_range", nullable=False)

    # 6) exclusion constraint (needs btree_gist)
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute(
        """
    DO $$
    BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_constraint WHERE conname = 'no_overlap_per_room'
        ) THEN
            ALTER TABLE booking
            ADD CONSTRAINT no_overlap_per_room
            EXCLUDE USING gist (
                room_id WITH =,
                occupied_range WITH &&
            );
        END IF;
    END$$;
    """
    )


def downgrade():
    op.execute("ALTER TABLE booking DROP CONSTRAINT IF EXISTS no_overlap_per_room")
    op.execute("DROP TRIGGER IF EXISTS booking_set_occupied_range_trg ON booking")
    op.execute("DROP FUNCTION IF EXISTS booking_set_occupied_range()")
    op.drop_column("booking", "occupied_range")
