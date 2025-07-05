from sqlalchemy import (TIMESTAMP, CheckConstraint, Column, ForeignKey,
                        Integer, Text, func)

from . import Base


class Bookings(Base):

    __tablename__ = 'bookings'

    booking_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'))
    service_id = Column(Integer, ForeignKey('services.service_id'))
    slot_id = Column(Integer, ForeignKey('availabilities.slot_id'))
    status = Column(Text, default='pending')
    notes = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'confirmed', 'cancelled')", name='status_check'),
    )
