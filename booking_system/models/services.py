from sqlalchemy import Column, ForeignKey, Integer, Numeric, Text

from . import Base


class Services(Base):

    __tablename__ = 'services'

    service_id = Column(Integer, primary_key=True)
    business_id = Column(Integer, ForeignKey('businesses.business_id'))
    name = Column(Text, nullable=False)
    description = Column(Text)
    duration_minutes = Column(Integer)
    price = Column(Numeric(10, 2))
