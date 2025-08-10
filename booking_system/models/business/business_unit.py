import random
from enum import Enum

from faker import Faker
from sqlalchemy import Boolean, Column
from sqlalchemy import Enum as PgEnum
from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Session, relationship

from booking_system import get_logger
from booking_system.models.base import BaseModel
from booking_system.models.business import Business

logger = get_logger(__name__)
faker = Faker()


class UnitType(str, Enum):
    SALON = "salon"
    VAN = "van"
    MOBILE = "mobile"
    HOME_VISIT = "home_visit"


class BusinessUnit(BaseModel):
    """
    Represents a distinct operational site or mobile unit under a business.

    Used to define where services are physically offered. In many cases, a business
    will have a single unit, but support is included for franchises, salons, or mobile vans.
    """
    __tablename__ = "business_unit"
    __table_args__ = {
            'comment': 'Represents operational units (e.g., salons, vans) linked to a parent business.'
    }

    business_unit_id = Column(Integer, primary_key=True, comment="Unique ID for the business unit")
    business_id = Column(Integer, ForeignKey('business.business_id'), nullable=False, comment="Parent business ID")
    name = Column(String(100), nullable=False, default='Main Branch', comment="Name/label of the unit")
    unit_type = Column(
        PgEnum(
            UnitType,
            name="unit_type_enum",
            create_type=True,
            values_callable=lambda obj: [e.value for e in obj]),
        nullable=True,
        comment="Unit type: salon, van, mobile, etc."
    )
    address_line1 = Column(String(255), nullable=False, comment="Address line 1")
    address_line2 = Column(String(255), nullable=True, comment="Address line 2 (optional)")
    city = Column(String(100), nullable=False, comment="City")
    postcode = Column(String(20), nullable=False, comment="Postcode")
    country = Column(String(100), default='UK', comment="Country (default: UK)")
    latitude = Column(Float, nullable=True, comment="Latitude for mapping")
    longitude = Column(Float, nullable=True, comment="Longitude for mapping")
    is_active = Column(Boolean, default=True, comment="Marks whether this unit is currently operational")

    # Relationships
    business = relationship("Business", back_populates="units", cascade="all, delete-orphan")
    employees = relationship("Employee", back_populates="business_unit", cascade="all, delete-orphan")
    availabilities = relationship("Availability", back_populates="business_unit", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<BusinessUnit(id={self.business_unit_id}, name={self.name})>"

    @classmethod
    def factory(cls, business_id: int, name: str = "Main Branch", **overrides) -> "BusinessUnit":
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
                unit = cls.factory(business_id=business.business_id, name=name)
                db.add(unit)
                db.flush()
                business_unit_ids.append(unit.business_unit_id)

        db.commit()
        logger.info(f"Seeded {len(business_unit_ids)} business units across {len(businesses)} businesses.")
