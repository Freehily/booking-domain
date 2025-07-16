import random
from typing import List

from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.booking import Booking

fake = Faker()


def seed_bookings(
    db: Session,
    user_ids: List[int],
    pet_ids: List[int],
    availability_ids: List[int],
    count: int = 10
) -> List[int]:
    """
    Seeds the Booking table with fake bookings linked to users, pets, and availability slots.

    Args:
        db (Session): SQLAlchemy session.
        user_ids (List[int]): List of user IDs.
        pet_ids (List[int]): List of pet IDs.
        availability_ids (List[int]): List of availability slot IDs.
        count (int): Number of bookings to create.

    Returns:
        List[int]: List of created booking IDs.
    """
    bookings = []
    for _ in range(count):
        booking = Booking(
            user_id=random.choice(user_ids),
            pet_id=random.choice(pet_ids),
            availability_id=random.choice(availability_ids),
            status=random.choice(['pending', 'confirmed', 'cancelled']),
            notes=fake.sentence(),
            price_at_booking=random.randint(2000, 5000),
            payment_status=random.choice(['unpaid', 'paid', 'refunded'])
        )
        db.add(booking)
        bookings.append(booking)

    db.commit()
    return [b.booking_id for b in bookings]
