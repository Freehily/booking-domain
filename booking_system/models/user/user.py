# import random
# from enum import Enum
# from typing import Optional

# from faker import Faker
# from sqlalchemy import Boolean, Column, Integer, String, Index
# from sqlalchemy import Enum as PgEnum
# from sqlalchemy.orm import Session, relationship

# from booking_system import get_logger
# from booking_system.models.base import BaseModel

# logger = get_logger(__name__)
# faker = Faker()


# class UserRole(str, Enum):
#     """
#     Platform-wide user roles (authn identity level).
#     """
#     CONSUMER = "consumer"
#     ADMIN = "admin"
#     EMPLOYEE = "employee"
#     OWNER = "owner"


# class User(BaseModel):
#     """
#     Core user identity model tied to Firebase authentication.

#     Minimal, stable identifiers only. Mutable profile/contact/address live in
#     their own tables to keep this row lean and rarely-changing.
#     """
#     __tablename__ = "user"
#     __table_args__ = (
#         Index("ix_user_role_active", "role", "is_active"),
#         {"comment": "Core user identity; links Firebase Auth to internal user_id."},
#     )

#     user_id = Column(Integer, primary_key=True, comment="Internal platform user ID")
#     firebase_uid = Column(
#         String(128),
#         unique=True,
#         index=True,
#         nullable=False,
#         comment="UID from Firebase Auth for identity mapping",
#     )
#     role = Column(
#         PgEnum(
#             UserRole,
#             name="user_role_enum",
#             create_type=True,
#             values_callable=lambda obj: [e.value for e in obj]),
#         nullable=False,
#         default=UserRole.CONSUMER,
#         comment="User's platform role",
#     )
#     is_active = Column(
#         Boolean,
#         nullable=False,
#         default=True,
#         comment="Marks whether the user is currently active",
#     )

#     # Relationships
#     profiles = relationship("UserProfile", uselist=False, back_populates="user", cascade="all, delete-orphan")
#     contacts = relationship("UserContact", back_populates="user", cascade="all, delete-orphan")
#     addresses = relationship("UserAddress", back_populates="user", cascade="all, delete-orphan")
#     employees = relationship("Employee", back_populates="user", cascade="all, delete-orphan")
#     bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")
#     pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")

#     def __repr__(self):
#         return f"<User(id={self.user_id}, role={self.role}, active={self.is_active})>"

#     @classmethod
#     def factory(cls, role: UserRole = UserRole.CONSUMER) -> "User":
#         return cls(
#             firebase_uid=faker.uuid4(),
#             role=role,
#             is_active=(random.randint(1, 10) != 5),
#         )

#     @classmethod
#     def seed(cls, db: Session, count: Optional[int] = 10):
#         users = [cls.factory() for _ in range(count)]
#         db.add_all(users)
#         db.commit()
#         logger.info(f"Seeded {count} users.")
