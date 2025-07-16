import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from booking_system.models.availability import Availability


def seed_availabilities(db: Session, business_unit_ids: list[int], days_ahead: int = 7) -> list[int]:
    """
    Seeds the Availability table with bookable slots for the next N days.

    Args:
        session: SQLAlchemy session.
        business_unit_ids: List of business unit IDs.
        days_ahead: Number of days to create availabilities for.

    Returns:
        List of availability IDs created.
    """
    availability_ids = []
    slot_length = timedelta(minutes=30)
    start_hour = 9
    end_hour = 17

    for unit_id in business_unit_ids:
        for day_offset in range(days_ahead):
            current_day = datetime.utcnow().date() + timedelta(days=day_offset)
            for hour in range(start_hour, end_hour):
                start_time = datetime.combine(current_day, datetime.min.time()) + timedelta(hours=hour)
                end_time = start_time + slot_length
                availability = Availability(
                    business_unit_id=unit_id,
                    start_time=start_time,
                    end_time=end_time,
                    is_booked=random.choice([False, False, False, True]),  # Mostly unbooked
                    is_blocked=random.choice([False, False, False, True])  # Occasionally blocked
                )
                db.add(availability)
                db.flush()
                availability_ids.append(availability.availability_id)

    db.commit()
    return availability_ids
