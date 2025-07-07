from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer

from . import Base


class Availabilities(Base):

    __tablename__ = 'availabilities'

    availability_id = Column(Integer, primary_key=True)
    business_id = Column(Integer, ForeignKey('businesses.business_id'), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    is_booked = Column(Boolean, default=False)
