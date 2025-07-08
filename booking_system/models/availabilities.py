from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer
from . import Base


class Availabilities(Base):
    """
    Represents a 15-minute bookable slot for a business.

    Attributes:
        availability_id (int): Primary key.
        business_id (int): FK to the business offering the slot.
        service_variant_id (int): FK to the specific service variant, nullable for generic slots.
        start_time (datetime): Start of the slot.
        end_time (datetime): End of the slot.
        is_booked (bool): Whether the slot is already booked.
    """

    __tablename__ = 'availabilities'

    availability_id = Column(Integer, primary_key=True)
    business_id = Column(Integer, ForeignKey('businesses.business_id'), nullable=False)
    service_variant_id = Column(Integer, ForeignKey('service_variants.variant_id'), nullable=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    is_booked = Column(Boolean, default=False)
