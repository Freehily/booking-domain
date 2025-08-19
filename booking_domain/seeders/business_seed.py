from __future__ import annotations

import random
import uuid
from dataclasses import dataclass

from faker import Faker
from sqlalchemy.orm import Session

from booking_domain.models.business.business import Business
from booking_domain.models.business.business_unit import BusinessUnit

faker = Faker()


@dataclass(frozen=True)
class City:
    name: str
    lon: float
    lat: float


UK_CITIES: list[City] = [
    City("London", -0.1278, 51.5074),
    City("Manchester", -2.2446, 53.4839),
    City("Birmingham", -1.8936, 52.4831),
    City("Leeds", -1.5491, 53.8008),
    City("Glasgow", -4.2518, 55.8642),
    City("Bristol", -2.5879, 51.4545),
    City("Liverpool", -2.9779, 53.4084),
    City("Edinburgh", -3.1883, 55.9533),
    City("Cardiff", -3.1791, 51.4816),
    City("Belfast", -5.9301, 54.5973),
]


def wkt_point(lon: float, lat: float) -> str:
    """Return a WKT Point with SRID for PostGIS."""
    return f"SRID=4326;POINT({lon} {lat})"


def _unit_policy_defaults() -> dict:
    """Explicit defaults so seeds don't rely on DB server defaults."""
    return {
        "min_duration_minutes": 30,
        "max_duration_minutes": 240,
        "duration_step_minutes": 15,
        "buffer_before_minutes": 0,
        "buffer_after_minutes": 15,
    }


def create_business(
    db: Session,
    *,
    name: str | None = None,
    email: str | None = None,
    phone_number: str | None = None,
) -> Business:
    b = Business(
        id=uuid.uuid4(),
        name=name or faker.company(),
        email=email or faker.unique.company_email(),
        phone_number=(phone_number or faker.msisdn())[:20],
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


def create_unit(
    db: Session,
    *,
    business_id: uuid.UUID,
    name: str = "Main Branch",
    unit_type: str = "salon",
    city: City | None = None,
    is_active: bool | None = None,
    overrides: dict | None = None,
) -> BusinessUnit:
    c = city or random.choice(UK_CITIES)
    data: dict = {
        "id": uuid.uuid4(),
        "business_id": business_id,
        "name": name,
        "unit_type": unit_type,
        "address_line1": faker.street_address(),
        "address_line2": faker.secondary_address(),
        "city": c.name,
        "postcode": faker.postcode(),
        "country": "UK",
        "tzid": "Europe/London",
        "geom": wkt_point(c.lon, c.lat),
        "is_active": True if is_active is None else is_active,
        **_unit_policy_defaults(),  # ← make policy columns non-null everywhere
    }
    if overrides:
        data.update(overrides)

    u = BusinessUnit(**data)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def seed_businesses(
    db: Session,
    *,
    count: int = 5,
    units_range: tuple[int, int] = (1, 3),
    deterministic: bool = False,
) -> list[tuple[Business, list[BusinessUnit]]]:
    """Create N businesses; each gets 1..k units. Returns [(business, [units...]), ...]"""
    if deterministic:
        Faker.seed(1337)
        random.seed(1337)

    out: list[tuple[Business, list[BusinessUnit]]] = []
    for _ in range(count):
        biz = create_business(db)
        units: list[BusinessUnit] = []
        k = random.randint(*units_range)
        for i in range(k):
            nm = "Main Branch" if i == 0 else f"{faker.word().capitalize()} Branch"
            units.append(create_unit(db, business_id=biz.id, name=nm))
        out.append((biz, units))
    return out


def seed_demo(db: Session) -> list[tuple[Business, list[BusinessUnit]]]:
    """Deterministic, human-readable demo data."""
    Faker.seed(2025)
    random.seed(2025)

    results: list[tuple[Business, list[BusinessUnit]]] = []

    paws = create_business(db, name="Paws & Co", email="hello@paws.co")
    results.append(
        (
            paws,
            [
                create_unit(db, business_id=paws.id, name="Main Branch", city=UK_CITIES[0]),
                create_unit(db, business_id=paws.id, name="North Branch", city=UK_CITIES[1]),
            ],
        )
    )

    groom = create_business(db, name="GroomHub", email="hi@groomhub.example")
    results.append(
        (
            groom,
            [
                create_unit(db, business_id=groom.id, name="Main Branch", city=UK_CITIES[3]),
                create_unit(db, business_id=groom.id, name="South Branch", city=UK_CITIES[2]),
            ],
        )
    )

    return results
