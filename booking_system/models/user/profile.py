import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


class UserProfile(BaseModel):
    __tablename__ = "user_profile"
    __table_args__ = {"comment": "User profile details (1:1 with AppUser)."}

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        primary_key=True,
    )

    title: Mapped[str | None] = mapped_column(String(32))
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    profile_picture_url: Mapped[str | None] = mapped_column(String(255))

    # Relationships
    user = relationship("AppUser", back_populates="profile", passive_deletes=True)
