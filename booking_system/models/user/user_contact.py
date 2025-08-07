# from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
# from sqlalchemy.orm import relationship

# from booking_system.models.base import Base, TimestampMixin


# class UserContact(Base, TimestampMixin):
#     """
#     Stores one or more contact methods for each user.
#     Useful for managing multiple emails or phone numbers.
#     """
#     __tablename__ = 'user_contact'
#     __table_args__ = {
#         'comment': 'Stores one or more contact methods for each user.'
#     }

#     contact_id = Column(Integer, primary_key=True)
#     user_id = Column(Integer, ForeignKey('user.user_id'), nullable=False)
#     email = Column(String(255), nullable=True, comment="Email address")
#     phone_number = Column(String(20), nullable=True, comment="Phone number")
#     preferred = Column(Boolean, default=False, comment="Is this the preferred contact method?")

#     # Relationships
#     user = relationship("User", back_populates="contacts")
