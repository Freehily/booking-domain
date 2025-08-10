# from sqlalchemy import (Boolean, CheckConstraint, Column, DateTime, ForeignKey,
#                         Index, Integer)
# from sqlalchemy.orm import Session, relationship

# from booking_system.models.base import BaseModel


# class Availability(BaseModel):
#     """
#     Represents a bookable time slot for a specific business unit,
#     created by a user (typically an employee/owner).
#     """
#     __tablename__ = "availability"
#     __table_args__ = (
#         CheckConstraint("start_time < end_time", name="ck_availability_time_window"),
#         Index("ix_availability_unit_start", "business_unit_id", "start_time"),
#         {"comment": "Bookable time slots for services at business units."},
#     )

#     availability_id = Column(Integer, primary_key=True)
#     business_unit_id = Column(Integer, ForeignKey("business_unit.business_unit_id"), nullable=False)
#     user_id = Column(Integer, ForeignKey("user.user_id"), nullable=False, comment="Creator of this slot")

#     start_time = Column(DateTime, nullable=False)
#     end_time = Column(DateTime, nullable=False)

#     is_booked = Column(Boolean, default=False, comment="Denormalised flag; true if a booking exists for this slot")
#     is_blocked = Column(Boolean, default=False, comment="Manually blocked; not bookable")

#     # Relationships
#     business_unit = relationship("BusinessUnit", back_populates="availabilities")
#     user = relationship("User", back_populates="availabilities")
#     bookings = relationship("Booking", back_populates="availability", cascade="all, delete-orphan")

#     def __repr__(self):
#         return f"<Availability(id={self.availability_id}, unit={self.business_unit_id}, start={self.start_time})>"

#     @classmethod
#     def seed(cls, db: Session):
#         ...
