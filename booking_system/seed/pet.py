import random

from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.pet import Pet

fake = Faker()


def seed_pets(db: Session, user_ids: list[int], pets_per_user: tuple = (1, 2)) -> list[int]:
    """
    Seeds the Pet table with pets assigned to given users.

    Args:
        session: SQLAlchemy session.
        user_ids: List of user IDs to attach pets to.
        pets_per_user: Tuple of min/max pets per user.

    Returns:
        List of pet IDs created.
    """
    pet_ids = []
    species_options = ["dog", "cat", "rabbit", "parrot", "hamster"]
    breeds = {
        "dog": ["Labrador", "Poodle", "Bulldog", "Beagle"],
        "cat": ["Siamese", "Persian", "Maine Coon", "British Shorthair"],
        "rabbit": ["Netherland Dwarf", "Lop", "Lionhead"],
        "parrot": ["African Grey", "Macaw", "Cockatiel"],
        "hamster": ["Syrian", "Roborovski", "Dwarf"]
    }

    for user_id in user_ids:
        for _ in range(random.randint(*pets_per_user)):
            species = random.choice(species_options)
            pet = Pet(
                user_id=user_id,
                name=fake.first_name(),
                species=species,
                breed=random.choice(breeds[species]),
                date_of_birth=fake.date_of_birth(minimum_age=1, maximum_age=15),
                notes=fake.sentence()
            )
            db.add(pet)
            db.flush()
            pet_ids.append(pet.pet_id)

    db.commit()
    return pet_ids
