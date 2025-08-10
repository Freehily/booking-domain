from __future__ import annotations

import uuid
from enum import Enum
from typing import TYPE_CHECKING, Optional

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.business.business import Business
    from booking_system.models.business.business_unit_profile import BusinessUnitProfile
    from booking_system.models.business.employee import Employee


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

    # GiST index in migration
    geom: Mapped[Optional[str]] = mapped_column(Geometry(geometry_type="POINT", srid=4326))

    # Booking policy defaults (rooms can override later)
    min_duration_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=sa_text("15")
    )
    max_duration_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=sa_text("180")
    )
    duration_step_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=sa_text("15")
    )
    buffer_before_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=sa_text("0")
    )
    buffer_after_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=sa_text("0")
    )

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa_text("true"))

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="units", passive_deletes=True)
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
    rooms = relationship(
        "BusinessUnitRoom",
        back_populates="business_unit",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<BusinessUnit(id={self.id}, name={self.name})>"
