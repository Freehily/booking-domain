import random
from enum import Enum
from typing import Optional

from faker import Faker
from sqlalchemy import Boolean, Column
from sqlalchemy import Enum as PgEnum
from sqlalchemy import Integer, String
from sqlalchemy.orm import Session, relationship

from booking_system import get_logger
from booking_system.models.base import BaseModel

logger = get_logger(__name__)
faker = Faker()


class UserRole(str, Enum):
    """
    Defines user-level access roles within the system.
    """
    CONSUMER = "consumer"  # Regular end-user booking appointments
    ADMIN = "admin"        # Platform admin with elevated access
    EMPLOYEE = "employee"  # Employee for a business/business unit
    OWNER = "owner"        # Owner of a business


class User(BaseModel):
    """
    Core user identity model, tied to Firebase authentication.

    Stores persistent identifiers and minimal metadata to authenticate and assign users
    a role within the platform. Additional user data (profile, contact, address) is
    modeled in related tables for normalization.
    """
    __tablename__ = 'user'
    __table_args__ = {
        'comment': 'Core user identity, minimal info to link Firebase Auth with internal system.'
    }

    user_id = Column(
        Integer,
        primary_key=True,
        comment="Internal platform user ID (auto-incremented)"
    )

    firebase_uid = Column(
        String(128),
        unique=True,
        index=True,
        nullable=False,
        comment="UID provided by Firebase Auth for identity mapping"
    )

    role = Column(
        PgEnum(UserRole, name="user_role_enum", create_type=True),
        nullable=False,
        default=UserRole.CONSUMER.value,
        comment="Defines the user's platform role (e.g., consumer or admin)"
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        comment="Marks whether the employee is currently active in the system"
    )

    # Relationships
    profiles = relationship("UserProfile", uselist=False, back_populates="user", cascade="all, delete-orphan")
    contacts = relationship("UserContact", back_populates="user", cascade="all, delete-orphan")
    addresses = relationship("UserAddress", back_populates="user", cascade="all, delete-orphan")
    employees = relationship("Employee", back_populates="user", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")
    pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.user_id}, role={self.role})>"

    @classmethod
    def factory(cls, role: str = UserRole.CONSUMER.value) -> "User":
        return cls(
            firebase_uid=faker.uuid4(),
            role=role,
            is_active=random.randint(1, 10) != 5,
        )

    @classmethod
    def seed(cls, db: Session, count: Optional[int] = 10):
        """
        Seeds the database with fake users using the factory.

        Args:
            db (Session): Active SQLAlchemy session.
            count (int): Number of users to create (default: 10)
        """
        users = [cls.factory() for _ in range(count)]
        db.add_all(users)
        db.commit()
        logger.info(f"Seeded {count} users.")
