from typing import Optional

from faker import Faker
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Session, relationship

from booking_system import get_logger
from booking_system.models.base import BaseModel

logger = get_logger(__name__)
faker = Faker()


class Business(BaseModel):
    """
    Represents a business entity on the platform that offers grooming services.

    Each business is linked to an authentication identity (Firebase) and can manage services,
    locations, and customer bookings.
    """
    __tablename__ = "business"
    __table_args__ = {
        'comment': 'Businesses core business login and identity information.'
    }

    business_id = Column(
        Integer,
        primary_key=True,
        comment="Unique ID for the business"
    )

    firebase_uid = Column(
        String(128),
        unique=True,
        index=True,
        nullable=False,
        comment="Firebase UID for login/authentication"
    )

    name = Column(
        String(150),
        nullable=False,
        comment="Business name"
    )

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        comment="Business contact email"
    )

    phone_number = Column(
        String(20),
        nullable=True,
        comment="Optional contact number"
    )

    # Relationships
    profile = relationship("BusinessProfile", back_populates="business")
    units = relationship("BusinessUnit", back_populates="business", cascade="all, delete-orphan")
    employees = relationship("Employee", back_populates="business", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Business(id={self.business_id}, name={self.name})>"

    @classmethod
    def factory(cls) -> "Business":
        return cls(
            firebase_uid=faker.uuid4(),
            name=f"{faker.company()} {faker.company_suffix()}",
            company_email=faker.unique.company_email(),
            company_phone_number=faker.phone_number()[:20],
        )

    @classmethod
    def seed(cls, db: Session, count: Optional[int] = 10):
        """
        Seed the Business table with fake business identities.

        Args:
            db (Session): SQLAlchemy session.
            count (Optional[int]): Number of fake businesses to create.
        """
        for _ in range(count):
            db.add(cls.factory())

        db.commit()
        logger.info(f"Seeded {count} businesses.")
