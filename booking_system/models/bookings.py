from sqlalchemy import (TIMESTAMP, CheckConstraint, Column, ForeignKey,
                        Integer, Text, func)

from . import Base


class Bookings(Base):
    """
    Represents a booking made by a user for a specific service variant
    at a specific availability slot.
    """

    __tablename__ = 'bookings'

    booking_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    service_variant_id = Column(Integer, ForeignKey('service_variants.variant_id'), nullable=False)
    slot_id = Column(Integer, ForeignKey('availabilities.availability_id'), nullable=False)
    status = Column(Text, default='pending')
    notes = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'confirmed', 'cancelled')", name='status_check'),
    )
