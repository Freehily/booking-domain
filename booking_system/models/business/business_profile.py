# from sqlalchemy import Column, ForeignKey, Integer, String, Text
# from sqlalchemy.orm import relationship

# from booking_system.models.base import BaseModel


# class BusinessProfile(BaseModel):
#     """
#     Represents the public-facing profile of a business, including marketing content.

#     This data is shown in search results, business listings, and promotional pages.
#     """
#     __tablename__ = "business_profile"
#     __table_args__ = {
#         'comment': 'Contains marketing and branding data for a business.'
#     }

#     profile_id = Column(Integer, primary_key=True, comment="Unique ID for the profile")
#     business_id = Column(Integer, ForeignKey("business.business_id"), nullable=False, comment="Associated business ID")
#     tagline = Column(String(255), nullable=True, comment="Short catchy tagline")
#     bio = Column(Text, nullable=True, comment="Longer business description")
#     website_url = Column(String(255), nullable=True, comment="Business website URL")
#     instagram_handle = Column(String(100), nullable=True, comment="Instagram username")
#     facebook_handle = Column(String(100), nullable=True, comment="Facebook username")

#     #  Relationships
#     business = relationship("Business", back_populates="profile")
