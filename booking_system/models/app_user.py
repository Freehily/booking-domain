from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.domain.roles import AppRoleKey
from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.booking import Booking
    from booking_system.models.business.employee import Employee
    from booking_system.models.pet import Pet
    from booking_system.models.user.address import UserAddress
    from booking_system.models.user.contact import UserContact
    from booking_system.models.user.profile import UserProfile


class AppUser(BaseModel):
    """
    Core user identity; links Firebase UID to platform role.
    This model represents a user in the booking system, linking their Firebase UID
    to a specific role within the platform. It includes relationships to various
    user-related entities such as addresses, contacts, and bookings.
    """

    __tablename__ = "app_user"
    __table_args__ = (
        Index("ix_app_user_role_active", "role_key", "is_active"),
        {"comment": "Core user identity; links Firebase UID to platform role."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for the user.",
    )

    firebase_uid: Mapped[str] = mapped_column(
        String(128),
        unique=True,
        index=True,
        nullable=False,
        comment="Firebase user ID (from Firebase Auth).",
    )
    role_key: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("app_role.role_key", ondelete="RESTRICT"),
        nullable=False,
        server_default=sa_text(f"'{AppRoleKey.CONSUMER.value}'"),
        comment="FK to app_role.role_key (e.g., consumer, owner, employee, admin).",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("true"),
        comment="Whether the user is active.",
    )

    # Relationships
    employees: Mapped[list[Employee]] = relationship(
        "Employee",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    addresses: Mapped[list[UserAddress]] = relationship(
        "UserAddress",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    contacts: Mapped[list[UserContact]] = relationship(
        "UserContact",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    profile: Mapped[Optional[UserProfile]] = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    bookings: Mapped[list[Booking]] = relationship(
        "Booking",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    pets: Mapped[list[Pet]] = relationship(
        "Pet",
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<AppUser(id={self.id}, role={self.role_key}, active={self.is_active})>"
