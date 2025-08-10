import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, String
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.app_user import AppUser


class UserContact(BaseModel):
    """
    Contact methods for a user.
    A row may hold an email, a phone, or both. At least one must be present.
    """

    __tablename__ = "user_contact"
    __table_args__ = (
        # At least one of email/phone must be set
        CheckConstraint(
            "(email IS NOT NULL) OR (phone IS NOT NULL)",
            name="ck_contact_has_email_or_phone",
        ),
        # Partial unique indexes (Postgres) — no dup emails/phones per user
        Index(
            "uq_user_email",
            "user_id",
            "email",
            unique=True,
            postgresql_where=sa_text("email IS NOT NULL"),
        ),
        Index(
            "uq_user_phone",
            "user_id",
            "phone",
            unique=True,
            postgresql_where=sa_text("phone IS NOT NULL"),
        ),
        {"comment": "Contact methods for a user (email/phone)."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for this contact row.",
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
        comment="Owner user.",
    )

    # Email is case-insensitive via CITEXT
    email: Mapped[str | None] = mapped_column(
        CITEXT,
        nullable=True,
        comment="Email address (case-insensitive).",
    )
    phone: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
        comment="Phone number (E.164 recommended in app layer).",
    )
    preferred: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("false"),
        comment="Marks this contact as preferred.",
    )

    # Relationships
    user: Mapped["AppUser"] = relationship(
        "AppUser",
        back_populates="contacts",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<UserContact(id={self.id}, user={self.user_id}, email={self.email}, phone={self.phone})>"
