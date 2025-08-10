import uuid
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from booking_system.models.app_user import AppUser
from booking_system.models.booking import Booking
from booking_system.models.business.business_unit_room import BusinessUnitRoom


def seed_demo_bookings(db: Session) -> None:
    # Make sure there is at least one consumer
    consumer = db.query(AppUser).filter_by(role_key="consumer").first()
    if not consumer:
        consumer = AppUser(
            id=uuid.uuid4(), firebase_uid=str(uuid.uuid4()), role_key="consumer", is_active=True
        )
        db.add(consumer)
        db.flush()

    now_utc = datetime.utcnow().replace(tzinfo=ZoneInfo("UTC"))
    for room in db.query(BusinessUnitRoom).all():
        # two back-to-back non-overlapping bookings today
        start1 = now_utc.replace(hour=10, minute=0, second=0, microsecond=0)
        end1 = start1 + timedelta(minutes=60)
        db.add(
            Booking(
                id=uuid.uuid4(),
                room_id=room.id,
                user_id=consumer.id,
                starts_at_utc=start1,
                ends_at_utc=end1,
                buffer_before=10,
                buffer_after=10,
                status_key="confirmed",
            )
        )
        start2 = end1 + timedelta(minutes=10)  # respect buffer
        end2 = start2 + timedelta(minutes=45)
        db.add(
            Booking(
                id=uuid.uuid4(),
                room_id=room.id,
                user_id=consumer.id,
                starts_at_utc=start2,
                ends_at_utc=end2,
                buffer_before=5,
                buffer_after=5,
                status_key="hold",
            )
        )
    db.commit()
