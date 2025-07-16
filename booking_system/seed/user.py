import random
import uuid

from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.user import (User, UserAddress, UserContact,
                                        UserProfile)

fake = Faker()


def seed_users(db: Session, num_users: int = 10) -> list[int]:
    """
    Seeds the User table with random users and returns a list of user_ids.
    Also seeds UserProfile, UserAddress, and UserContact for each user.
    """
    user_ids = []

    for _ in range(num_users):
        # Create user
        user = User(
            firebase_uid=str(uuid.uuid4()),
            role=random.choice(["consumer", "admin"]),
        )
        db.add(user)
        db.flush()  # Get auto-generated user_id
        user_ids.append(user.user_id)

        # Profile
        profile = UserProfile(
            user_id=user.user_id,
            title=random.choice(["Mr", "Ms", "Dr", "Mx"]),
            forename=fake.first_name(),
            surname=fake.last_name(),
            date_of_birth=fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
            profile_picture_url=fake.image_url()
        )
        db.add(profile)

        # Addresses
        for _ in range(random.randint(1, 2)):
            address = UserAddress(
                user_id=user.user_id,
                address_line1=fake.street_address(),
                address_line2=fake.secondary_address(),
                city=fake.city(),
                postcode=fake.postcode(),
                country="UK",
                address_type=random.choice(["home", "billing", "work"]),
                is_primary=random.choice([True, False])
            )
            db.add(address)

        # Contacts
        for _ in range(random.randint(1, 2)):
            contact = UserContact(
                user_id=user.user_id,
                email=fake.email(),
                phone_number=fake.phone_number()[:20],  # Trim if too long
                preferred=random.choice([True, False])
            )
            db.add(contact)

    db.commit()
    return user_ids
