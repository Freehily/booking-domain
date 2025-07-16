from sqlalchemy import (CheckConstraint, Column, ForeignKey, Integer, String,
                        Text)
from sqlalchemy.orm import relationship

from booking_system.models.base import Base, TimestampMixin


class Booking(Base, TimestampMixin):
    """
    Represents a user's booking for a specific service at a chosen time slot.
    """
    __tablename__ = 'booking'
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'confirmed', 'cancelled')", name='status_check'),
        {
            'comment': 'Stores user bookings for service variants at specific availability slots.'
        }
    )

    booking_id = Column(Integer, primary_key=True, comment="Unique booking ID")
    user_id = Column(Integer, ForeignKey('user.user_id'), nullable=False, comment="User making the booking")
    pet_id = Column(Integer, ForeignKey('pet.pet_id'), nullable=False, comment="Pet receiving the service")
    availability_id = Column(Integer, ForeignKey('availability.availability_id'), nullable=False, comment="Chosen availability slot")

    status = Column(Text, default='pending', comment="Booking status: pending, confirmed, or cancelled")
    notes = Column(Text, nullable=True, comment="Optional notes or special instructions")
    price_at_booking = Column(Integer, nullable=True, comment="Snapshot of price at time of booking")
    payment_status = Column(String(20), nullable=True, comment="e.g., unpaid, paid, refunded")

    # Relationships
    availability = relationship("Availability", back_populates="bookings")
