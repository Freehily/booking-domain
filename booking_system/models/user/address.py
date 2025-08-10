import uuid
from typing import TYPE_CHECKING

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.app_user import AppUser


class UserAddress(BaseModel):
    """
    Structured addresses for users; one optional primary.
    """

    __tablename__ = "user_address"
    __table_args__ = (
        CheckConstraint("address_type in ('home','billing','work')", name="address_type_valid"),
        {"comment": "Structured addresses for users; one optional primary."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, comment="Unique identifier for the address."
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
        comment="Foreign key to the user this address belongs to.",
    )

    address_line1: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="First line of the address."
    )
    address_line2: Mapped[str | None] = mapped_column(
        String(255), comment="Second line of the address."
    )
    city: Mapped[str] = mapped_column(String(100), nullable=False, comment="City of the address.")
    postcode: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="Postcode of the address."
    )
    country: Mapped[str] = mapped_column(
        String(100), nullable=False, default="UK", comment="Country of the address."
    )
    address_type: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        server_default="home",
        comment="Type of address (home, billing, work).",
    )
    is_primary: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("false"),
        comment="Is this the primary address for the user?",
    )

    # Relationships
    user: Mapped["AppUser"] = relationship(
        "AppUser", back_populates="addresses", passive_deletes=True
    )
    geom: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326))
