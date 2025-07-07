from sqlalchemy import (TIMESTAMP, Column, Float, ForeignKey, Integer, Text,
                        func)
from sqlalchemy.orm import relationship

from booking_system.models import Base
from booking_system.models.users import Users


class Businesses(Base):
    """
    Represents a pet grooming business.

    Attributes:
        business_id (int): Primary key.
        owner_user_id (int): Foreign key to the owning user.
        name (str): Business name.
        description (str): Optional description of services.
        contact_email (str): Contact email for customers.
        longitude (float): Geographical longitude of the business.
        latitude (float): Geographical latitude of the business.
        created_at (timestamp): Time the business was added to the system.
    """
    __tablename__ = 'businesses'

    business_id = Column(Integer, primary_key=True)
    owner_user_id = Column(Integer, ForeignKey('users.user_id'))
    name = Column(Text, nullable=False)
    description = Column(Text)
    contact_email = Column(Text)
    longitude = Column(Float)
    latitude = Column(Float)
    created_at = Column(TIMESTAMP, server_default=func.now())

    owner = relationship(Users)
