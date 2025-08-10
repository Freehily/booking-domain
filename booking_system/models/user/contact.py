import uuid

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


class UserContact(BaseModel):
    __tablename__ = "user_contact"
    __table_args__ = (
        UniqueConstraint("user_id", "kind", "value", name="uq_contact_per_user_and_value"),
        CheckConstraint("kind in ('email','phone')", name="kind_valid"),
        {"comment": "Contact methods for a user (email/phone)."},
    )

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
    )
    kind: Mapped[str] = mapped_column(String(16), nullable=False)  # 'email' | 'phone'
    value: Mapped[str] = mapped_column(
        CITEXT, nullable=False
    )  # case-insensitive for emails; fine for phones too
    preferred: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=sa_text("false")
    )
    user = relationship("AppUser", back_populates="contacts", passive_deletes=True)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)  # 'email' | 'phone'
    value: Mapped[str] = mapped_column(
        CITEXT, nullable=False
    )  # case-insensitive for emails; fine for phones too
    preferred: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=sa_text("false")
    )

    # Relationships
    user = relationship("AppUser", back_populates="contacts", passive_deletes=True)
