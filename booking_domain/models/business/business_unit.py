from __future__ import annotations

import uuid
from enum import Enum
from typing import TYPE_CHECKING, Optional

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_domain.models.base import BaseModel

if TYPE_CHECKING:
    from booking_domain.models.availability import UnitException, UnitWeeklyHours
    from booking_domain.models.business.business import Business
    from booking_domain.models.business.business_unit_profile import BusinessUnitProfile
    from booking_domain.models.business.business_unit_room import BusinessUnitRoom
    from booking_domain.models.business.employee import Employee
    from booking_domain.models.user.service_subscription import ServiceSubscription


class UnitType(str, Enum):
    SALON = "salon"
    VAN = "van"
    MOBILE = "mobile"
    HOME_VISIT = "home_visit"


class BusinessUnit(BaseModel):
    """
    Operational location or mobile unit under a business.
    """

    __tablename__ = "business_unit"
    __table_args__ = (
        UniqueConstraint("business_id", "name", name="uq_unit_name_per_business"),
        {"comment": "Operational units (salons, vans, etc.) linked to a business."},
    )

    business_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business.id", ondelete="CASCADE"),
        nullable=False,
        comment="Foreign key to the business this unit belongs to.",
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="Main Branch",
        comment="Name of the business unit.",
    )
    unit_type: Mapped[Optional[str]] = mapped_column(
        String(32), nullable=True, comment="Type of the unit (e.g., salon, van)."
    )
    address_line1: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="First line of the address."
    )
    address_line2: Mapped[Optional[str]] = mapped_column(
        String(255), comment="Second line of the address."
    )
    city: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="City of the business unit."
    )
    postcode: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="Postal code of the business unit."
    )
    country: Mapped[str] = mapped_column(
        String(100),
        default="UK",
        nullable=False,
        comment="Country of the business unit.",
    )

    # Timezone & Geo
    tzid: Mapped[str] = mapped_column(
        String(64),
        default="Europe/London",
        nullable=False,
        comment="Timezone identifier for the business unit.",
    )

    # GiST index in migration
    geom: Mapped[Optional[str]] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        comment="Geographic location of the business unit.",
    )

    # Booking policy defaults (rooms can override later)
    min_duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sa_text("15"),
        comment="Minimum booking duration in minutes.",
    )
    max_duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sa_text("180"),
        comment="Maximum booking duration in minutes.",
    )
    duration_step_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sa_text("15"),
        comment="Duration step in minutes for bookings.",
    )
    buffer_before_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sa_text("0"),
        comment="Buffer time before bookings in minutes.",
    )
    buffer_after_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sa_text("0"),
        comment="Buffer time after bookings in minutes.",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("true"),
        comment="Is the business unit active?",
    )

    # Relationships
    business: Mapped["Business"] = relationship(
        back_populates="units", passive_deletes=True
    )
    employees: Mapped[list["Employee"]] = relationship(
        "Employee",
        back_populates="business_unit",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    profile: Mapped["BusinessUnitProfile"] = relationship(
        "BusinessUnitProfile",
        back_populates="business_unit",
        uselist=False,
        cascade="all, delete-orphan",
    )
    rooms: Mapped[list["BusinessUnitRoom"]] = relationship(
        "BusinessUnitRoom",
        back_populates="business_unit",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    weekly_hours: Mapped[list["UnitWeeklyHours"]] = relationship(
        "UnitWeeklyHours",
        back_populates="business_unit",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    exceptions: Mapped[list["UnitException"]] = relationship(
        "UnitException",
        back_populates="business_unit",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # service_subscriptions: Mapped[list["ServiceSubscription"]] = relationship(
    #     "ServiceSubscription",
    #     back_populates="business_unit",
    #     cascade="all, delete-orphan",
    #     passive_deletes=True,
    # )

    def __repr__(self) -> str:
        return f"<BusinessUnit(id={self.id}, name={self.name})>"
