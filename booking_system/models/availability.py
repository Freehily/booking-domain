from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship

from booking_system.models.base import Base, TimestampMixin


class Availability(Base, TimestampMixin):
    """
    Represents bookable time slots for services at business locations.
    """
    __tablename__ = "availability"
    __table_args__ = {
        'comment': 'Represents bookable time slots for services at business locations.'
    }

    availability_id = Column(Integer, primary_key=True)
    business_unit_id = Column(Integer, ForeignKey('business_unit.business_unit_id'), nullable=False)

    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    is_booked = Column(Boolean, default=False, comment="True if already booked")
    is_blocked = Column(Boolean, default=False, comment="True if admin has manually blocked this slot")

    # Relationships
    bookings = relationship("Booking", back_populates="availability")
