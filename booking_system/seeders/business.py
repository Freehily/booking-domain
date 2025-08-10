from __future__ import annotations

import uuid

from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.business.business import Business
from booking_system.models.business.business_unit import BusinessUnit

faker = Faker()


def create_business(db: Session, *, name: str | None = None, email: str | None = None) -> Business:
    b = Business(
        id=uuid.uuid4(), name=name or faker.company(), email=email or faker.company_email()
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


def create_unit(db: Session, *, business_id: uuid.UUID, name: str = "Main Branch") -> BusinessUnit:
    # WKT point to avoid extra libs in seed path
    wkt = "SRID=4326;POINT(-2.244644 53.483959)"
    u = BusinessUnit(
        id=uuid.uuid4(),
        business_id=business_id,
        name=name,
        unit_type="salon",
        address_line1=faker.street_address(),
        city=faker.city(),
        postcode=faker.postcode(),
        country="UK",
        tzid="Europe/London",
        geom=wkt,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def seed_businesses(
    db: Session, *, count: int = 5, units_range: tuple[int, int] = (1, 3)
) -> list[tuple[Business, list[BusinessUnit]]]:
    out = []
    for _ in range(count):
        b = create_business(db)
        units = []
        for i in range(faker.random_int(*units_range)):
            nm = "Main Branch" if i == 0 else f"{faker.word().capitalize()} Branch"
            units.append(create_unit(db, business_id=b.id, name=nm))
        out.append((b, units))
    return out
