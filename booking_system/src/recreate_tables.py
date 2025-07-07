import hashlib
from datetime import date, datetime, time, timedelta

import click
from sqlalchemy.orm import Session

from booking_system.db import engine, get_db
from booking_system.models import Base
from booking_system.models.availabilities import Availabilities
from booking_system.models.bookings import Bookings  # noqa: F401
from booking_system.models.businesses import Businesses
from booking_system.models.service_variants import ServiceVariant
from booking_system.models.services import Services
from booking_system.models.users import Users


def fake_hash(pwd: str) -> str:
    return hashlib.sha256(pwd.encode()).hexdigest()


def reset_database():
    """
    Drops and recreates all tables in the database.
    WARNING: This wipes existing data.
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def seed_users(db: Session) -> list:
    """
    Seeds initial users who own the businesses.
    Returns the list of created users.
    """
    users = [
        Users(name="Alice Groomer", email="alice@paws.com", password_hash=fake_hash("alice123")),
        Users(name="Bob Clippers", email="bob@scruffypup.com", password_hash=fake_hash("bob123")),
        Users(name="Catherine Whiskers", email="cat@whiskerwonders.com", password_hash=fake_hash("cat123")),
    ]
    db.add_all(users)
    db.commit()
    return users


def seed_businesses(db: Session, users: list):
    """
    Seeds businesses associated with the seeded users.
    """
    business_data = [
        {
            "name": "Paws & Relax",
            "description": "Luxury grooming and spa for your pets.",
            "contact_email": "relax@paws.com",
            "longitude": -0.1276,
            "latitude": 51.5072,
            "owner_user_id": users[0].user_id,
        },
        {
            "name": "The Scruffy Pup",
            "description": "Affordable grooming in a cozy setting.",
            "contact_email": "info@scruffypup.com",
            "longitude": -1.5486,
            "latitude": 53.8008,
            "owner_user_id": users[1].user_id,
        },
        {
            "name": "Whisker Wonders",
            "description": "Cat specialists — we pamper your feline with love and care.",
            "contact_email": "meow@whiskerwonders.com",
            "longitude": -3.1883,
            "latitude": 55.9533,
            "owner_user_id": users[2].user_id,
        },
    ]

    businesses = [Businesses(**biz) for biz in business_data]
    db.add_all(businesses)
    db.commit()


def seed_services(db: Session):
    """
    Seeds the global services that a business (e.g., pet groomer) might offer.
    """
    base_services = [
        Services(name="Full Groom", description="Complete grooming with wash, trim, and styling."),
        Services(name="Bath & Brush", description="Quick bath with blow dry and brushing."),
        Services(name="Nail Clipping", description="Gentle nail trim and smoothing."),
        Services(name="Ear Cleaning", description="Thorough yet gentle cleaning of ears."),
        Services(name="Teeth Brushing", description="Basic dental care for fresh breath."),
    ]
    db.add_all(base_services)
    db.commit()


def seed_service_variants(db: Session):
    """
    Attaches each service to each business with pet type and size-specific durations and pricing.
    """
    businesses = db.query(Businesses).all()
    services = db.query(Services).all()

    pet_types = ["Dog", "Cat"]
    sizes = ["Small", "Medium", "Large"]

    for business in businesses:
        for service in services:
            for pet in pet_types:
                for size in sizes:
                    duration = 30 if size == "Small" else 45 if size == "Medium" else 60
                    base_price = {
                        "Full Groom": 40,
                        "Bath & Brush": 25,
                        "Nail Clipping": 10,
                        "Ear Cleaning": 12,
                        "Teeth Brushing": 15
                    }.get(service.name, 20)
                    price = base_price + (5 if size == "Medium" else 10 if size == "Large" else 0)

                    variant = ServiceVariant(
                        service_id=service.service_id,
                        business_id=business.business_id,
                        pet_type=pet,
                        size=size,
                        duration_minutes=duration,
                        price=price
                    )
                    db.add(variant)
    db.commit()


def seed_availabilities(db: Session):
    """
    Seeds availability slots for each business in 15-minute intervals
    from 9 AM to 5 PM for the next 7 days.
    """
    businesses = db.query(Businesses).all()
    today = date.today()
    days_ahead = 7

    for business in businesses:
        for day_offset in range(days_ahead):
            current_date = today + timedelta(days=day_offset)
            current_time = datetime.combine(current_date, time(9, 0))  # 9:00 AM
            end_of_day = datetime.combine(current_date, time(17, 0))   # 5:00 PM

            while current_time < end_of_day:
                end_time = current_time + timedelta(minutes=15)

                slot = Availabilities(
                    business_id=business.business_id,
                    start_time=current_time,
                    end_time=end_time,
                    is_booked=False
                )
                db.add(slot)
                current_time = end_time

    db.commit()


@click.command()
@click.option('--reset', is_flag=True, help='Reset the database (drop and recreate all tables).')
@click.option('--seed', is_flag=True, help='Seed the database with default data.')
def main(reset: bool, seed: bool):
    """
    CLI to manage your Booking System database.
    """
    db = next(get_db())

    if reset:
        reset_database()

    if seed:
        users = seed_users(db)
        seed_businesses(db, users)
        seed_services(db)
        seed_service_variants(db)
        seed_availabilities(db)
        click.secho("🎉 Seeding complete.", fg="green")


if __name__ == "__main__":
    main()
