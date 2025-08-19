import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from booking_domain.models.app_user import AppUser
from booking_domain.models.booking import Booking
from booking_domain.models.business.business_unit_room import BusinessUnitRoom


def _next_start_after(prev_end, prev_buffer_after_min: int, next_buffer_before_min: int):
    """Earliest legal start so that occupied ranges don't overlap."""
    gap = prev_buffer_after_min + next_buffer_before_min
    return prev_end + timedelta(minutes=gap)


def seed_demo_bookings(db: Session) -> None:
    # Ensure there is at least one consumer user
    consumer = db.query(AppUser).filter_by(role_key="consumer").first()
    if not consumer:
        consumer = AppUser(
            id=uuid.uuid4(),
            firebase_uid=str(uuid.uuid4()),
            role_key="consumer",
            is_active=True,
        )
        db.add(consumer)
        db.flush()

    now_utc = datetime.utcnow().replace(tzinfo=ZoneInfo("UTC"))

    for room in db.query(BusinessUnitRoom).all():
        # 1) First booking: 10:00–11:00 with 10/10 buffers
        start1 = now_utc.replace(hour=10, minute=0, second=0, microsecond=0)
        end1 = start1 + timedelta(minutes=60)
        b1 = Booking(
            id=uuid.uuid4(),
            room_id=room.id,
            user_id=consumer.id,
            starts_at_utc=start1,
            ends_at_utc=end1,
            buffer_before=10,
            buffer_after=10,
            status_key="confirmed",
        )
        db.add(b1)

        # 2) Second booking in SAME room:
        # must start after end1 + (prev_after + next_before) = 10 + 5 = 15 mins → 11:15
        start2 = _next_start_after(end1, prev_buffer_after_min=10, next_buffer_before_min=5)
        end2 = start2 + timedelta(minutes=45)
        b2 = Booking(
            id=uuid.uuid4(),
            room_id=room.id,
            user_id=consumer.id,
            starts_at_utc=start2,
            ends_at_utc=end2,
            buffer_before=5,
            buffer_after=5,
            status_key="hold",
        )
        db.add(b2)

    db.commit()
