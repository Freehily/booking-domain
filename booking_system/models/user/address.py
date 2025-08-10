import uuid

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


class UserAddress(BaseModel):
    __tablename__ = "user_address"
    __table_args__ = (
        CheckConstraint("address_type in ('home','billing','work')", name="address_type_valid"),
        {"comment": "Structured addresses for users; one optional primary."},
    )

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
    )

    address_line1: Mapped[str] = mapped_column(String(255), nullable=False)
    address_line2: Mapped[str | None] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    postcode: Mapped[str] = mapped_column(String(20), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False, default="UK")
    address_type: Mapped[str] = mapped_column(String(32), nullable=False, server_default="home")
    is_primary: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=sa_text("false")
    )

    # Relationships
    user = relationship("AppUser", back_populates="addresses", passive_deletes=True)
    geom: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326))
