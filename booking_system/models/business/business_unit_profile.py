# from sqlalchemy import Column, ForeignKey, Integer, String, Text
# from sqlalchemy.orm import Session, relationship

# from booking_system import get_logger
# from booking_system.models.base import BaseModel

# logger = get_logger(__name__)


# class BusinessUnitProfile(BaseModel):
#     """
#     Represents the public-facing profile of a business unit, including marketing content.

#     This data is shown in search results, business listings, and promotional pages.

#     In a lot of cases the business profile of a unit will match that of a business in general.
#     """
#     __tablename__ = "business_unit_profile"
#     __table_args__ = {
#         'comment': 'Contains marketing and branding data for a business unit.'
#     }

#     profile_id = Column(Integer, primary_key=True, comment="Unique ID for the profile")
#     business_unit_id = Column(
#         Integer, ForeignKey("business_unit.business_unit_id"),
#         nullable=False,
#         comment="Associated business ID"
#     )
#     profile_photo = Column(String(255), nullable=True, comment="URL of a profile photo")
#     tagline = Column(String(255), nullable=True, comment="Short catchy tagline")
#     bio = Column(Text, nullable=True, comment="Longer business description")
#     website_url = Column(String(255), nullable=True, comment="Business website URL")
#     instagram_handle = Column(String(100), nullable=True, comment="Instagram username")
#     facebook_handle = Column(String(100), nullable=True, comment="Facebook username")

#     #  Relationships
#     business_unit = relationship("BusinessUnit", back_populates="profile")

#     def __repr__(self):
#         return f"<BusinessUnitProfile(id={self.profile_id}, name={self.name})>"

#     @classmethod
#     def seed(cls, db: Session):
#         """
#         Seed the BusinessUnitProfile table.

#         Args:
#             db (Session): SQLAlchemy session.
#         """
#         ...
