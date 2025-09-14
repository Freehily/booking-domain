from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_domain.models.base import BaseModel

if TYPE_CHECKING:
    from booking_domain.models import AppUser  # adjust import if layout differs


class NotificationType(enum.StrEnum):
    BOOKINGS = "bookings"
    MARKETING = "marketing"
    SYSTEM = "system"


class NotificationChannel(enum.StrEnum):
    PUSH = "push"
    EMAIL = "email"
    SMS = "sms"


print(">>> Subscription model loaded")


# TODO: Look at GDPR to see if there should be a unique constraint or if it needs to
# serve as a history log for accepted and rejected permissions
class Subscription(BaseModel):
    """
    User-level preference per notification type & channel.
    """

    __tablename__ = "subscription"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "notification_type",
            "channel",
            name="uq_subscription_user_type_channel",
        ),
        # (Optional) Redundant with UNIQUE but keeps predictable name/order for planner
        Index(
            "idx_subscription_user_type_channel",
            "user_id",
            "notification_type",
            "channel",
        ),
        {"comment": "User-level notification subscription preferences."},
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
        comment="Foreign key to the user this address belongs to.",
    )

    notification_type: Mapped[NotificationType] = mapped_column(
        Enum(NotificationType, name="notification_type_enum"),
        nullable=False,
    )

    channel: Mapped[NotificationChannel] = mapped_column(
        Enum(NotificationChannel, name="notification_channel_enum"),
        nullable=False,
    )

    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("true"),
        comment="Enabled for this type+channel?",
    )

    # Relationships
    user: Mapped["AppUser"] = relationship(
        "AppUser", back_populates="subscriptions", passive_deletes=True
    )


# Helper (optional) – derive effective allow:
# (Pseudo, not executed in model file)
# SELECT t.token_id
# FROM tokens t
# JOIN app_user u ON u.firebase_uid = t.firebase_uid
# JOIN service_subscription ss ON ss.firebase_uid = u.firebase_uid
# WHERE ss.business_id = :biz
#   AND ss.is_active
#   AND EXISTS (
#       SELECT 1 FROM subscription s
#       WHERE s.firebase_uid = u.firebase_uid
#         AND s.notification_type = :type
#         AND s.channel = :channel
#         AND s.is_enabled
#   )
#   AND t.is_active;
