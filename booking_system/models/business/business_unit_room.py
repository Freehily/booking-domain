import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, SmallInteger, String
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.booking import Booking
    from booking_system.models.business.business_unit import BusinessUnit


class BusinessUnitRoom(BaseModel):
    """
    Represents a room/groomer/space available in a business unit.
    """

    __tablename__ = "business_unit_room"
    __table_args__ = {"comment": "Rooms available in a business unit."}

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for the room.",
    )
    business_unit_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=False,
        comment="Foreign key to the business unit this room belongs to.",
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False, comment="Name of the room.")
    capacity: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        server_default=sa_text("1"),
        comment="Capacity of the room.",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("true"),
        comment="Indicates if the room is active.",
    )

    # Relationships
    business_unit: Mapped["BusinessUnit"] = relationship(back_populates="rooms")
    bookings: Mapped[list["Booking"]] = relationship(
        "Booking", back_populates="room", cascade="all, delete-orphan", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<BusinessUnitRoom(id={self.id}, unit_id={self.business_unit_id})>"
