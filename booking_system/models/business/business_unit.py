from __future__ import annotations

import uuid
from enum import Enum
from typing import TYPE_CHECKING, Optional

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from booking_system.models.base import Model

if TYPE_CHECKING:
    from booking_system.models.business.business import Business


class UnitType(str, Enum):
    SALON = "salon"
    VAN = "van"
    MOBILE = "mobile"
    HOME_VISIT = "home_visit"


class BusinessUnit(Model):
    """
    Operational location or mobile unit under a business.
    """

    __tablename__ = "business_unit"
    __table_args__ = (
        UniqueConstraint("business_id", "name", name="uq_unit_name_per_business"),
        {"comment": "Operational units (salons, vans, etc.) linked to a business."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    business_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("business.id", ondelete="CASCADE"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False, default="Main Branch")
    unit_type: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    address_line1: Mapped[str] = mapped_column(String(255), nullable=False)
    address_line2: Mapped[Optional[str]] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    postcode: Mapped[str] = mapped_column(String(20), nullable=False)
    country: Mapped[str] = mapped_column(String(100), default="UK", nullable=False)

    # Timezone & Geo
    tzid: Mapped[str] = mapped_column(String(64), default="Europe/London", nullable=False)
    geom: Mapped[Optional[str]] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326)
    )  # GiST index in migration

    # Booking policy defaults (rooms can override later)
    min_duration_minutes: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    max_duration_minutes: Mapped[int] = mapped_column(Integer, default=180, nullable=False)
    duration_step_minutes: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    buffer_before_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    buffer_after_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="units", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<BusinessUnit(id={self.id}, name={self.name})>"

    @classmethod
    def factory(cls, business_id: int, name: str = "Main Branch", **overrides) -> "BusinessUnit":
        import random

        from faker import Faker

        faker = Faker()
        data = {
            "business_id": business_id,
            "name": name,
            "unit_type": random.choice(list(UnitType)).value,
            "address_line1": faker.street_address(),
            "address_line2": faker.secondary_address(),
            "city": faker.city(),
            "postcode": faker.postcode(),
            "country": "UK",
            "latitude": round(faker.latitude(), 6),
            "longitude": round(faker.longitude(), 6),
            "is_active": False if random.randint(1, 8) == 4 else True,
        }
        data.update(overrides)
        return cls(**data)

    @classmethod
    def seed(cls, db: Session):
        """
        Seed the BusinessUnit table with 1-3 fake operational units per business.

        Args:
            db (Session): SQLAlchemy session.
        """
        import random

        from faker import Faker

        from booking_system import get_logger

        faker = Faker()
        logger = get_logger(__name__)

        businesses = db.query(Business).all()

        if not businesses:
            logger.info("No businesses found. Seeding businesses first.")
            Business.seed(db=db)
            businesses = db.query(Business).all()

        business_unit_ids = []

        for business in businesses:
            unit_count = random.randint(1, 3)

            for i in range(unit_count):
                name = "Main Branch" if i == 0 else f"{faker.word().capitalize()} Branch"
                unit = cls.factory(business_id=business.id, name=name)
                db.add(unit)
                db.flush()
                business_unit_ids.append(unit.id)

        db.commit()
        logger.info(
            f"Seeded {len(business_unit_ids)} business units across {len(businesses)} businesses."
        )
