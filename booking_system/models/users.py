from sqlalchemy import (TIMESTAMP, CheckConstraint, Column, Integer, String,
                        Text, func)

from . import Base


class Users(Base):

    __tablename__ = 'users'

    user_id = Column(Integer, primary_key=True)
    name = Column(Text, nullable=False)
    email = Column(Text, unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role = Column(String, default='consumer')
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        CheckConstraint("role IN ('consumer', 'business_owner', 'admin')", name='role_check'),
    )
