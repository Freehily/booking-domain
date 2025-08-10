import uuid
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.app_user import AppUser


class UserProfile(BaseModel):
    """
    User profile details (1:1 with AppUser).
    This model contains personal information about the user, such as their name,
    date of birth, and profile picture URL. It is linked to the AppUser model
    through a one-to-one relationship, where each user has exactly one profile.
    """

    __tablename__ = "user_profile"
    __table_args__ = (
        CheckConstraint(
            "(date_of_birth IS NULL) OR (date_of_birth <= CURRENT_DATE)",
            name="ck_profile_dob_past",
        ),
        Index("ix_user_profile_name", "last_name", "first_name"),
        {"comment": "User profile details (1:1 with AppUser)."},
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        primary_key=True,
        comment="The ID of the user this profile belongs to.",
    )

    title: Mapped[str | None] = mapped_column(
        String(32), comment="The title of the user (e.g., Mr, Ms, Dr)."
    )
    first_name: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="The first name of the user."
    )
    last_name: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="The last name of the user."
    )
    date_of_birth: Mapped[date | None] = mapped_column(
        Date, comment="The date of birth of the user."
    )
    profile_picture_url: Mapped[str | None] = mapped_column(
        String(255), comment="URL to the user's profile picture."
    )

    # Relationships
    user: Mapped["AppUser"] = relationship(
        "AppUser",
        back_populates="profile",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<UserProfile(user_id={self.user_id}, name={self.first_name} {self.last_name})>"
