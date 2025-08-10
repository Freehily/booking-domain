# booking_system/seeders/pet_seed.py
import uuid

from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.app_user import AppUser
from booking_system.models.pet import Pet

faker = Faker()


def seed_pets(db: Session, per_user: int = 1) -> None:
    users = db.query(AppUser).filter_by(role_key="consumer", is_active=True).all()
    for u in users:
        existing = db.query(Pet).filter_by(owner_id=u.id).count()
        for _ in range(max(0, per_user - existing)):
            db.add(
                Pet(
                    id=uuid.uuid4(),
                    owner_id=u.id,
                    name=faker.first_name(),
                    species="dog",
                    breed=faker.word().title(),
                    notes=None,
                )
            )
    db.commit()
