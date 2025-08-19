from __future__ import annotations

from sqlalchemy import CheckConstraint, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from booking_system.models.base import LookupModel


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


class EmployeeRole(LookupModel):
    __tablename__ = "employee_role"
    __table_args__ = {"comment": "Allowed roles for Employee rows."}

    role_key: Mapped[str] = mapped_column(
        String(32), primary_key=True, comment="Unique key for the employee role."
    )
    display_name: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="Display name for the employee role."
    )
    description: Mapped[str | None] = mapped_column(
        Text, comment="Description of the employee role."
    )


class BookingStatus(LookupModel):
    __tablename__ = "booking_status"
    __table_args__ = {"comment": "Lookup of allowed booking statuses."}

    status_key: Mapped[str] = mapped_column(
        String(32), primary_key=True, comment="Unique key for the booking status."
    )
    description: Mapped[str | None] = mapped_column(
        String(255), comment="Description of the booking status."
    )
