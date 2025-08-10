import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import CITEXT, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.business.business_unit import BusinessUnit
    from booking_system.models.business.employee import Employee


class Business(BaseModel):
    """
    Business entity representing a tenant in the booking system.
    """

    __tablename__ = "business"
    __table_args__ = {"comment": "Tenant-level business entity."}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, comment="Business ID."
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False, comment="Business name.")
    email: Mapped[Optional[str]] = mapped_column(
        CITEXT, nullable=True, index=True, comment="Contact email."
    )
    phone_number: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, comment="Optional contact number."
    )

    # Relationships
    units: Mapped[List["BusinessUnit"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    employees: Mapped[list["Employee"]] = relationship(
        back_populates="business", cascade="all, delete-orphan", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<Business(id={self.id}, name={self.name})>"
