import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


class BusinessUnitProfile(BaseModel):
    """
    Public-facing profile for a unit (used in search/listing pages).
    One-to-one with BusinessUnit.
    """

    __tablename__ = "business_unit_profile"
    __table_args__ = {"comment": "Marketing & branding data for a business unit."}

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    profile_photo: Mapped[str | None] = mapped_column(String(255))
    tagline: Mapped[str | None] = mapped_column(String(255))
    bio: Mapped[str | None] = mapped_column(Text)
    website_url: Mapped[str | None] = mapped_column(String(255))
    instagram_handle: Mapped[str | None] = mapped_column(String(100))
    facebook_handle: Mapped[str | None] = mapped_column(String(100))

    # Relationship
    business_unit = relationship("BusinessUnit", back_populates="profile", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<BusinessUnitProfile(id={self.id}, unit_id={self.business_unit_id})>"
