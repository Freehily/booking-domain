from __future__ import annotations

from enum import StrEnum

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from booking_domain.models.base import LookupModel


class EmployeeRoleKey(StrEnum):

    STAFF = "staff"
    GROOMER = "groomer"
    MANAGER = "manager"
    ADMIN = "admin"


EMPLOYEE_ROLES = [
    {
        "role_key": EmployeeRoleKey.STAFF.value,
        "display_name": "Staff",
        "description": "Standard staff",
    },
    {
        "role_key": EmployeeRoleKey.GROOMER.value,
        "display_name": "Groomer",
        "description": "Performs grooming",
    },
    {
        "role_key": EmployeeRoleKey.MANAGER.value,
        "display_name": "Manager",
        "description": "Manages a unit",
    },
    {
        "role_key": EmployeeRoleKey.ADMIN.value,
        "display_name": "Admin",
        "description": "Business admin",
    },
]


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
