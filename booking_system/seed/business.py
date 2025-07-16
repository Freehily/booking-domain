from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.business import (Business, BusinessProfile,
                                            BusinessUnit)

faker = Faker()


def seed_business_profiles(db: Session, count: int = 10):
    """
    Seed the BusinessProfile table with fake marketing content.

    Args:
        db (Session): SQLAlchemy session object.
        count (int): Number of profiles to seed. Default is 10.
    """
    businesses = db.query(Business).all()

    if not businesses:
        print("❌ No businesses found. Please seed businesses first.")
        return

    for _ in range(count):
        business = faker.random_element(businesses)

        profile = BusinessProfile(
            business_id=business.business_id,
            tagline=faker.catch_phrase(),
            bio=faker.paragraph(nb_sentences=5),
            website_url=faker.url(),
            instagram_handle=faker.user_name(),
            facebook_handle=faker.user_name()
        )
        db.add(profile)

    db.commit()
    print(f"✅ Seeded {count} business profiles.")


def seed_business_units(db: Session, count_per_business: int = 2) -> list[int]:
    """
    Seed the BusinessUnit table with fake operational units tied to existing businesses.

    Args:
        db (Session): SQLAlchemy session.
        count_per_business (int): Number of units per business to seed.
    """
    businesses = db.query(Business).all()

    if not businesses:
        print("❌ No businesses found. Please seed businesses first.")
        return

    business_unit_ids = []
    for business in businesses:
        for _ in range(count_per_business):
            unit = BusinessUnit(
                business_id=business.business_id,
                name=f"{faker.word().capitalize()} Branch",
                address_line1=faker.street_address(),
                address_line2=faker.secondary_address(),
                city=faker.city(),
                postcode=faker.postcode(),
                country="UK",
                latitude=str(faker.latitude()),
                longitude=str(faker.longitude())
            )
            db.add(unit)
            db.flush()
            business_unit_ids.append(unit.business_unit_id)

    db.commit()
    print(f"✅ Seeded {len(businesses) * count_per_business} business units.")
    return business_unit_ids


def seed_businesses(db: Session, count: int = 10):
    """
    Seed the Business table with fake business identities.

    Args:
        db (Session): SQLAlchemy session.
        count (int): Number of fake businesses to create.
    """
    for _ in range(count):
        business = Business(
            firebase_uid=faker.uuid4(),
            name=f"{faker.company()} {faker.company_suffix()}",
            email=faker.unique.company_email(),
            phone_number=faker.phone_number()[:20],
            contact_name=faker.name()
        )
        db.add(business)

    db.commit()
    print(f"✅ Seeded {count} businesses.")
