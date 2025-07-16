from sqlalchemy import CheckConstraint, Column, Integer, String
from sqlalchemy.orm import relationship

from booking_system.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """
    Core user identity model, tied to Firebase authentication.

    This table stores only persistent, rarely changing user identifiers.
    All user-specific details (names, contacts, addresses) are separated out.
    """
    __tablename__ = 'user'
    __table_args__ = (
        CheckConstraint("role IN ('consumer', 'admin')", name='role_check'),
        {'comment': 'Core user identity, minimal info to link Firebase Auth with internal system.'}
    )

    user_id = Column(Integer, primary_key=True, comment="Internal user ID")
    firebase_uid = Column(String(128), unique=True, nullable=False, comment="UID from Firebase Auth")
    role = Column(String(20), default='consumer', nullable=False, comment="User access level")

    # Relationships
    profiles = relationship("UserProfile", uselist=False, back_populates="user")
    contacts = relationship("UserContact", back_populates="user", cascade="all, delete-orphan")
    addresses = relationship("UserAddress", back_populates="user", cascade="all, delete-orphan")
