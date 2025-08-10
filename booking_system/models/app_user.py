import uuid

from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


class AppUser(BaseModel):
    __tablename__ = "app_user"
    __table_args__ = (
        Index("ix_app_user_role_active", "role_key", "is_active"),
        {"comment": "Core user identity; links Firebase UID to platform role."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    firebase_uid: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)

    # Enforced by FK to app_role; default requires that 'consumer' row exists
    role_key: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("app_role.role_key", ondelete="RESTRICT"),
        nullable=False,
        server_default="consumer",
    )

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa_text("true"))

    employees = relationship("Employee", back_populates="user", cascade="all, delete-orphan")

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa_text("true"))

    # Relationships
    employees = relationship("Employee", back_populates="user", cascade="all, delete-orphan")
    addresses = relationship("UserAddress", back_populates="user", cascade="all, delete-orphan")
    contacts = relationship("UserContact", back_populates="user", cascade="all, delete-orphan")
    profile = relationship("UserProfile", back_populates="user", cascade="all, delete-orphan")
