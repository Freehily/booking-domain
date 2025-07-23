from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from booking_system.models.base import Base, TimestampMixin


class BusinessUnit(Base, TimestampMixin):
    """
    Represents a distinct operational site or mobile unit under a business.

    Used to define where services are physically offered. In many cases, a business
    will have a single unit, but support is included for franchises, salons, or mobile vans.
    """
    __tablename__ = "business_unit"
    __table_args__ = {
        'comment': 'Represents operational units (e.g., salons, vans) linked to a parent business.'
    }

    business_unit_id = Column(Integer, primary_key=True, comment="Unique ID for the business unit")
    business_id = Column(Integer, ForeignKey('business.business_id'), nullable=False, comment="Parent business ID")
    firebase_uid = Column(String(128), unique=True, nullable=False,comment="Firebase UID for login/authentication for staff")
    name = Column(String(100), nullable=True, comment="Name/label of the unit (e.g., 'Van 1', 'Main Branch')")
    address_line1 = Column(String(255), nullable=False, comment="Address line 1")
    address_line2 = Column(String(255), nullable=True, comment="Address line 2 (optional)")
    city = Column(String(100), nullable=False, comment="City")
    postcode = Column(String(20), nullable=False, comment="Postcode")
    country = Column(String(100), default='UK', comment="Country (default: UK)")
    latitude = Column(String(50), nullable=True, comment="Latitude for mapping")
    longitude = Column(String(50), nullable=True, comment="Longitude for mapping")

    # Relationships
    business = relationship("Business", back_populates="units")
