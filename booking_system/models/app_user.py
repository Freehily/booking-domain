import uuid
from typing import TYPE_CHECKING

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
    __tablename__ = "app_user"
    __table_args__ = (
        Index("ix_app_user_role_active", "role_key", "is_active"),
        {"comment": "Core user identity; links Firebase UID to platform role."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    firebase_uid: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)

    role_key: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("app_role.role_key", ondelete="RESTRICT"),
        nullable=False,
        server_default=AppRoleKey.CONSUMER.value,
    )

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa_text("true"))

    # Relationships
    employees: Mapped[list["Employee"]] = relationship(
        "Employee", back_populates="user", cascade="all, delete-orphan"
    )

    addresses: Mapped[list["UserAddress"]] = relationship(
        "UserAddress", back_populates="user", cascade="all, delete-orphan"
    )
    contacts: Mapped[list["UserContact"]] = relationship(
        "UserContact", back_populates="user", cascade="all, delete-orphan"
    )
    profile: Mapped["UserProfile | None"] = relationship(
        "UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    bookings: Mapped[list["Booking"]] = relationship(
        "Booking", back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
    pets: Mapped[list["Pet"]] = relationship(
        "Pet", back_populates="owner", cascade="all, delete-orphan", passive_deletes=True
    )
