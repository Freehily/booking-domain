from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String
from sqlalchemy import text as sa_text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_domain.models.base import BaseModel

if TYPE_CHECKING:
    from booking_domain.models import AppUser


class Tokens(BaseModel):
    """
    Core user identity; links Firebase UID to platform role.
    This model represents a user in the booking system, linking their Firebase UID
    to a specific role within the platform. It includes relationships to various
    user-related entities such as addresses, contacts, and bookings.
    """

    __tablename__ = "tokens"
    __table_args__ = {"comment": "Token store for FCM tokens."}

    # TODO: Remove if added as Mixin
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Unique identifier for the token.",
    )

    token_id: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="Unique identifier for the token."
    )

    firebase_uid: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("app_user.firebase_uid", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="""Firebase UID of the user. Not unique in this table as a user can have multiple
        tokens, for multiple devices.""",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("true"),
        index=True,
        comment="Indicates if the token is currently active",
    )

    notif_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=sa_text("0"),
        comment="Number of notifications sent using the token",
    )

    # Relationships
    app_user: Mapped[list[AppUser]] = relationship(
        "AppUser",
        back_populates="tokens",
        passive_deletes=True,
    )
