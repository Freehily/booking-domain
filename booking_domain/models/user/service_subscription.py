# from __future__ import annotations

# import uuid
# from typing import TYPE_CHECKING, List

# from sqlalchemy import Boolean, ForeignKey, Index, String, UniqueConstraint
# from sqlalchemy import text as sa_text
# from sqlalchemy.dialects.postgresql import UUID as PG_UUID
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from booking_domain.models.base import BaseModel

# if TYPE_CHECKING:
#     from booking_domain.models import AppUser  # adjust import if layout differs
#     from booking_domain.models.business.business_unit import BusinessUnit


# # TODO: Decide at what level to have subscriptions i.e. unit vs business
# # TODO: Decide if this will just be a "topics" table and if that will involve more than
# # just businesses
# class ServiceSubscription(BaseModel):
#     """
#     User subscribes to a specific business/service (independent of channels).
#     Combine with Subscription to decide final send eligibility.
#     """

#     __tablename__ = "service_subscription"
#     __table_args__ = (
#         UniqueConstraint(
#             "firebase_uid",
#             "business_unit_id",
#             name="uq_service_subscription_user_business",
#         ),
#         Index(
#             "idx_service_subscription_business_user", "business_unit_id", "firebase_uid"
#         ),
#         {"comment": "User opt-in to specific business/service notifications."},
#     )

#     firebase_uid: Mapped[str] = mapped_column(
#         String(64),
#         ForeignKey("app_user.firebase_uid", ondelete="CASCADE"),
#         nullable=False,
#         index=True,
#         comment="User subscriber.",
#     )

#     business_unit_id: Mapped[uuid.UUID] = mapped_column(
#         PG_UUID(as_uuid=True),
#         ForeignKey("business_unit.id", ondelete="CASCADE"),
#         nullable=False,
#         comment="Target business/service.",
#     )

#     is_active: Mapped[bool] = mapped_column(
#         Boolean,
#         nullable=False,
#         server_default=sa_text("true"),
#         comment="Active subscription to this business?",
#     )

#     # Relationships
#     user: Mapped["AppUser"] = relationship(
#         "AppUser", back_populates="subscriptions", passive_deletes=True
#     )

#     business_unit: Mapped[list["BusinessUnit"]] = relationship(
#         "BusinessUnit",
#         back_populates="service_subscriptions",
#         passive_deletes=True,
#     )
