from sqlalchemy import TIMESTAMP, Boolean, Column, ForeignKey, Integer

from . import Base


class Availabilities(Base):

    __tablename__ = 'availabilities'

    slot_id = Column(Integer, primary_key=True)
    business_id = Column(Integer, ForeignKey('businesses.business_id'))
    start_time = Column(TIMESTAMP)
    end_time = Column(TIMESTAMP)
    is_booked = Column(Boolean, default=False)
