from sqlalchemy import TIMESTAMP, Column, ForeignKey, Integer, Text, func

from . import Base


class Businesses(Base):

    __tablename__ = 'businesses'

    business_id = Column(Integer, primary_key=True)
    owner_user_id = Column(Integer, ForeignKey('users.user_id'))
    name = Column(Text, nullable=False)
    description = Column(Text)
    location = Column(Text)
    contact_email = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
