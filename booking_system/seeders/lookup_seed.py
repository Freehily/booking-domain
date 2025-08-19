from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from booking_system.models.lookups.booking_status import BOOKING_STATUSES, BookingStatus


def seed_booking_statuses(db: Session) -> None:
    t = BookingStatus.__table__
    stmt = insert(t).values(BOOKING_STATUSES)
    # upsert on primary key (status_key)
    stmt = stmt.on_conflict_do_update(
        index_elements=[t.c.status_key],
        set_={
            "status_key": stmt.excluded.status_key,
            "description": stmt.excluded.description,
        },
    )
    db.execute(stmt)
    db.commit()
    db.commit()
    db.commit()
