# from enum import Enum

# from sqlalchemy import Column
# from sqlalchemy import Enum as PgEnum
# from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
# from sqlalchemy.orm import Session, relationship

# from booking_system.models.base import BaseModel


# class BookingStatus(str, Enum):
#     PENDING = "pending"
#     CONFIRMED = "confirmed"
#     CANCELLED = "cancelled"


# class Booking(BaseModel):
#     """
#     A booking by a user for a pet into a specific availability slot.
#     """
#     __tablename__ = "booking"
#     __table_args__ = (
#         UniqueConstraint("availability_id", name="uq_booking_availability"),  # one booking per slot
#         {"comment": "Stores user bookings tied to specific availability slots."},
#     )

#     booking_id = Column(Integer, primary_key=True, comment="Unique booking ID")
#     user_id = Column(Integer, ForeignKey("user.user_id"), nullable=False, comment="Booking user")
#     pet_id = Column(Integer, ForeignKey("pet.pet_id"), nullable=False, comment="Pet being serviced")
#     availability_id = Column(Integer, ForeignKey("availability.availability_id"), nullable=False, comment="Chosen slot")

#     status = Column(
#         PgEnum(
#             BookingStatus,
#             name="booking_status_enum",
#             create_type=True,
#             values_callable=lambda obj: [e.value for e in obj]),
#         nullable=False,
#         default=BookingStatus.PENDING,
#         comment="Booking status",
#     )
#     notes = Column(Text, nullable=True, comment="Optional notes / special instructions")
#     price_at_booking = Column(Integer, nullable=True, comment="Price snapshot (minor units; e.g., pence)")
#     payment_status = Column(String(20), nullable=True, comment="e.g., unpaid, paid, refunded")

#     # Relationships
#     availability = relationship("Availability", back_populates="bookings")
#     user = relationship("User", back_populates="bookings")
#     pet = relationship("Pet", back_populates="bookings")

#     def __repr__(self):
#         return f"<Booking(id={self.booking_id}, status={self.status}, availability_id={self.availability_id})>"

#     @classmethod
#     def seed(cls, db: Session):
#         ...
