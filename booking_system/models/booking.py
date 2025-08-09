from enum import Enum

from sqlalchemy import Column
from sqlalchemy import Enum as PgEnum
from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Session, relationship

from booking_system.models.base import BaseModel


class BookingStatus(str, Enum):
    """
    Defines user-level access roles within the system.
    """
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Booking(BaseModel):
    """
    Represents a user's booking for a specific service at a chosen time slot.
    """
    __tablename__ = 'booking'
    __table_args__ = {
        'comment': 'Stores user bookings for service variants at specific availability slots.'
    }

    booking_id = Column(Integer, primary_key=True, comment="Unique booking ID")
    user_id = Column(Integer, ForeignKey('user.user_id'), nullable=False, comment="User making the booking")
    pet_id = Column(Integer, ForeignKey('pet.pet_id'), nullable=False, comment="Pet receiving the service")
    availability_id = Column(
        Integer, ForeignKey('availability.availability_id'), nullable=False, comment="Chosen availability slot")
    status = Column(
        PgEnum(BookingStatus, name="booking_status_enum", create_type=True),
        nullable=False,
        default=BookingStatus.PENDING.value,
        comment="Defines the booking status (e.g., pending, confirmed, or cancelled)"
    )
    notes = Column(Text, nullable=True, comment="Optional notes or special instructions")
    price_at_booking = Column(Integer, nullable=True, comment="Snapshot of price at time of booking")
    payment_status = Column(String(20), nullable=True, comment="e.g., unpaid, paid, refunded")

    # Relationships
    availability = relationship("Availability", back_populates="bookings")

    def __repr__(self):
        return f"<Booking(id={self.booking_id}, name={self.name})>"

    @classmethod
    def seed(cls, db: Session):
        """
        Seed the Booking table.

        Args:
            db (Session): SQLAlchemy session.
        """
        ...
