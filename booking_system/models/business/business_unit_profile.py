import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.business.business_unit import BusinessUnit


class BusinessUnitProfile(BaseModel):
    """
    Public-facing profile for a unit (used in search/listing pages).
    One-to-one with BusinessUnit.
    """

    __tablename__ = "business_unit_profile"
    __table_args__ = {"comment": "Marketing & branding data for a business unit."}

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for the business unit profile.",
    )

    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        comment="Foreign key to the business unit this profile belongs to.",
    )

    profile_photo: Mapped[str | None] = mapped_column(
        String(255), comment="URL of the profile photo for the business unit."
    )
    tagline: Mapped[str | None] = mapped_column(
        String(255), comment="Short tagline for the business unit."
    )
    bio: Mapped[str | None] = mapped_column(
        Text, comment="Detailed bio or description of the business unit."
    )
    website_url: Mapped[str | None] = mapped_column(
        String(255), comment="Website URL of the business unit."
    )
    instagram_handle: Mapped[str | None] = mapped_column(
        String(100), comment="Instagram handle of the business unit."
    )
    facebook_handle: Mapped[str | None] = mapped_column(
        String(100), comment="Facebook handle of the business unit."
    )

    # Relationships
    business_unit: Mapped["BusinessUnit"] = relationship(
        back_populates="profile",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<BusinessUnitProfile(id={self.id}, unit_id={self.business_unit_id})>"
