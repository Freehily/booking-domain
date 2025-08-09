from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import Session, relationship

from booking_system.models.base import BaseModel


class UserProfile(BaseModel):
    """
    Stores user-specific profile details that may change over time.
    """
    __tablename__ = 'user_profile'
    __table_args__ = {
        'comment': 'Stores user-specific profile details.'
    }

    profile_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.user_id'), nullable=False, unique=True)
    title = Column(String(100), nullable=True, comment="User's title, e.g., Mr, Ms, Dr")
    forename = Column(String(100), nullable=False, comment="First name")
    surname = Column(String(100), nullable=False, comment="Last name")
    date_of_birth = Column(String(20), nullable=True, comment="Optional date of birth")
    profile_picture_url = Column(String(255), nullable=True, comment="Optional profile image URL")

    # Relationships
    user = relationship("User", back_populates="profiles")

    def __repr__(self):
        return f"<UserProfile(id={self.profile_id}, name={self.name})>"

    @classmethod
    def seed(cls, db: Session):
        """
        Seed the UserProfile table.

        Args:
            db (Session): SQLAlchemy session.
        """
        ...
