import random
from datetime import datetime, timedelta

from faker import Faker
from sqlalchemy.exc import IntegrityError

from booking_system.db import SessionLocal
from booking_system.models.availabilities import Availabilities
from booking_system.models.businesses import Businesses
from booking_system.models.services import Services
from booking_system.models.users import Users

fake = Faker()
session = SessionLocal()


def create_users(n_owners=2, n_consumers=3):
    users = []
    for _ in range(n_owners):
        user = Users(
            name=fake.name(),
            email=fake.unique.email(),
            password_hash="hashed_password",
            role="business_owner"
        )
        session.add(user)
        users.append(user)
    for _ in range(n_consumers):
        user = Users(
            name=fake.name(),
            email=fake.unique.email(),
            password_hash="hashed_password",
            role="consumer"
        )
        session.add(user)
        users.append(user)
    session.commit()
    return users


def create_businesses(owners, count=2):
    businesses = []
    for owner in owners:
        for _ in range(count):
            biz = Businesses(
                owner_user_id=owner.user_id,
                name=fake.company(),
                description=fake.catch_phrase(),
                location=fake.city(),
                contact_email=fake.company_email()
            )
            session.add(biz)
            businesses.append(biz)
    session.commit()
    return businesses


def create_services(businesses, min_s=2, max_s=3):
    services = []
    for biz in businesses:
        for _ in range(random.randint(min_s, max_s)):
            svc = Services(
                business_id=biz.business_id,
                name=fake.bs().title(),
                description=fake.text(max_nb_chars=50),
                duration_minutes=random.choice([30, 45, 60]),
                price=round(random.uniform(10.0, 50.0), 2)
            )
            session.add(svc)
            services.append(svc)
    session.commit()
    return services


def create_availability(businesses, days=5, slots_per_day=2):
    availabilities = []
    for biz in businesses:
        for day_offset in range(days):
            for _ in range(slots_per_day):
                start = datetime.now() + timedelta(days=day_offset, hours=random.randint(9, 16))
                end = start + timedelta(minutes=random.choice([30, 60]))
                slot = Availabilities(
                    business_id=biz.business_id,
                    start_time=start,
                    end_time=end,
                    is_booked=False
                )
                session.add(slot)
                availabilities.append(slot)
    session.commit()
    return availabilities


def run_seed():

    print("🌱 Seeding data...")
    users = create_users()
    owners = [u for u in users if u.role == "business_owner"]
    businesses = create_businesses(owners)
    create_services(businesses)
    create_availability(businesses)
    print("✅ Done seeding!")


if __name__ == "__main__":
    try:
        run_seed()
    except IntegrityError as e:
        print("❌ Integrity error:", e)
        session.rollback()
    finally:
        session.close()
