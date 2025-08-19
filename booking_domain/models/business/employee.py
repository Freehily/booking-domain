import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_domain.models.base import BaseModel

if TYPE_CHECKING:
    from booking_domain.models.app_user import AppUser
    from booking_domain.models.business.business import Business
    from booking_domain.models.business.business_unit import BusinessUnit


class Employee(BaseModel):
    """
    A user assigned to a business, optionally scoped to a specific unit.
    If business_unit_id is NULL => org-wide role.
    """

    __tablename__ = "employee"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "business_id", "business_unit_id", name="uq_employee_assignment"
        ),
        CheckConstraint(
            "role_key in ('staff','manager','admin','groomer')", name="ck_employee_role"
        ),
        {"comment": "Employees of a business; optionally tied to a specific unit."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="unique employee ID",
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
        comment="Foreign key to the user this employee represents",
    )
    business_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business.id", ondelete="CASCADE"),
        nullable=False,
        comment="Foreign key to the business this employee belongs to",
    )
    business_unit_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=True,
        comment="Foreign key to the business unit this employee is assigned to (NULL for org-wide)",
    )
    role_key: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("employee_role.role_key", ondelete="RESTRICT"),
        nullable=False,
        server_default="staff",
        comment="Role of the employee (staff, manager, admin, groomer).",
    )
    can_view_all_units: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("false"),
        comment="Can this employee view all units in the business?",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa_text("true"),
        comment="Is the employee active?",
    )

    # Relationships
    user: Mapped["AppUser"] = relationship(
        back_populates="employees", passive_deletes=True
    )
    business: Mapped["Business"] = relationship(
        back_populates="employees", passive_deletes=True
    )
    business_unit: Mapped["BusinessUnit"] = relationship(
        back_populates="employees", passive_deletes=True
    )

    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, role={self.role_key}, business_id={self.business_id}, unit_id={self.business_unit_id})>"
