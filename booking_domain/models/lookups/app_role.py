from __future__ import annotations

from enum import StrEnum

from sqlalchemy import CheckConstraint, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from booking_domain.models.base import LookupModel


class AppRoleKey(StrEnum):
    CONSUMER = "consumer"
    EMPLOYEE = "employee"
    OWNER = "owner"
    ADMIN = "admin"


APP_ROLES = [
    {
        "role_key": AppRoleKey.CONSUMER.value,
        "display_name": "Consumer",
        "description": "End-customer using the app",
    },
    {
        "role_key": AppRoleKey.OWNER.value,
        "display_name": "Owner",
        "description": "Business owner",
    },
    {
        "role_key": AppRoleKey.EMPLOYEE.value,
        "display_name": "Employee",
        "description": "Staff account",
    },
    {
        "role_key": AppRoleKey.ADMIN.value,
        "display_name": "Admin",
        "description": "Platform admin",
    },
]


class AppRole(LookupModel):
    __tablename__ = "app_role"
    __table_args__ = (
        CheckConstraint("level >= 0 and level <= 100", name="ck_app_role_level_range"),
        {"comment": "Platform roles allowed for app_user (FK target)."},
    )

    role_key: Mapped[str] = mapped_column(
        String(32), primary_key=True, comment="Unique key for the role."
    )
    display_name: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="Display name for the role."
    )
    description: Mapped[str | None] = mapped_column(
        Text, comment="Description of the role."
    )

    level: Mapped[int] = mapped_column(SmallInteger, comment="Role level (0-100).")
