from __future__ import annotations

from sqlalchemy import CheckConstraint, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from booking_system.models.base import BaseModel


class AppRole(BaseModel):
    """
    Lookup table with one row per platform role, defines roles for users in the booking system.
    """

    __tablename__ = "app_role"
    __table_args__ = (
        CheckConstraint("level >= 0 and level <= 100", name="ck_app_role_level_range"),
        {"comment": "Platform roles allowed for app_user (FK target)."},
    )

    # Use a stable text key as PK (e.g., 'consumer','owner','employee','admin')
    role_key: Mapped[str] = mapped_column(String(32), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    # Optional hierarchy indicator for coarse auth decisions
    level: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    description: Mapped[str | None] = mapped_column(Text)
    # Optional hierarchy indicator for coarse auth decisions
    level: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)


class EmployeeRole(BaseModel):
    """
    Lookup table with one row per employee role, defines roles for employees in the booking system.
    """

    __tablename__ = "employee_role"
    __table_args__ = {"comment": "Allowed roles for Employee rows."}

    role_key: Mapped[str] = mapped_column(
        String(32), primary_key=True
    )  # 'staff','groomer','manager','admin'
    display_name: Mapped[str] = mapped_column(String(64), nullable=False)
