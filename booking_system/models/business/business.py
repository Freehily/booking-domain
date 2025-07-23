from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from booking_system.models.base import Base, TimestampMixin


class Business(Base, TimestampMixin):
    """
    Represents a business entity on the platform that offers grooming services.

    Each business is linked to an authentication identity (Firebase) and can manage services,
    locations, and customer bookings.
    """
    __tablename__ = "business"
    __table_args__ = {
        'comment': 'Businesses core business login and identity information.'
    }

    business_id = Column(Integer, primary_key=True, comment="Unique ID for the business")
    owner_firebase_uid = Column(
        String(128), unique=True, nullable=False,
        comment="Firebase UID for login/authentication for owner")
    name = Column(String(150), nullable=False, comment="Business name")
    email = Column(String(255), unique=True, nullable=False, comment="Business contact email")
    phone_number = Column(String(20), nullable=True, comment="Optional contact number")
    contact_name = Column(String(100), nullable=True, comment="Main contact person's name")

    # Relationships
    profile = relationship("BusinessProfile", back_populates="business")
    units = relationship("BusinessUnit", back_populates="business")
