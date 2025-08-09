from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import Session, relationship

from booking_system.models.base import BaseModel


class UserAddress(BaseModel):
    """
    Stores structured addresses for users.
    Allows for multiple address types (home, billing, etc.).
    """
    __tablename__ = 'user_address'
    __table_args__ = {
        'comment': 'Stores structured addresses for users.'
    }

    address_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.user_id'), nullable=False)
    address_line1 = Column(String(255), nullable=False, comment="Primary address line")
    address_line2 = Column(String(255), nullable=True, comment="Secondary address line (optional)")
    city = Column(String(100), nullable=False, comment="City or locality")
    postcode = Column(String(20), nullable=False, comment="Postcode")
    country = Column(String(100), nullable=False, default='UK', comment="Country")
    address_type = Column(String(50), nullable=True, comment="Type of address (e.g., billing, home, work)")
    is_primary = Column(Boolean, default=False, comment="Is this the user's primary address?")

    # Relationships
    user = relationship("User", back_populates="addresses")

    def __repr__(self):
        return f"<UserAddress(id={self.address_id}, name={self.name})>"

    @classmethod
    def seed(cls, db: Session):
        """
        Seed the UserAddress table.

        Args:
            db (Session): SQLAlchemy session.
        """
        ...
