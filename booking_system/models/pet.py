from sqlalchemy import Column, Date, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Session, relationship

from booking_system.models.base import BaseModel


class Pet(BaseModel):
    """
    Represents pets owned by users (consumers).
    """
    __tablename__ = "pet"
    __table_args__ = (
        Index("ix_pet_user_name", "user_id", "name"),
        {"comment": "Stores pet records linked to users."},
    )

    pet_id = Column(Integer, primary_key=True, comment="Unique pet ID")
    user_id = Column(Integer, ForeignKey("user.user_id"), nullable=False, comment="Owner's user ID")
    name = Column(String(100), nullable=False, comment="Pet's name")
    species = Column(String(50), nullable=False, comment="Pet species (e.g., dog, cat)")
    breed = Column(String(100), nullable=True, comment="Breed (optional)")
    date_of_birth = Column(Date, nullable=True, comment="Pet's date of birth")
    notes = Column(Text, nullable=True, comment="Additional info (e.g., temperament, allergies)")
    photo_url = Column(String(512), nullable=True, comment="URL of the pet's photo")

    # Relationships
    owner = relationship("User", back_populates="pets")
    bookings = relationship("Booking", back_populates="pet", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Pet(id={self.pet_id}, name={self.name})>"

    @classmethod
    def seed(cls, db: Session):
        """
        Seed the Pet table.

        Args:
            db (Session): SQLAlchemy session.
        """
        ...
