import uuid

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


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
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
    )
    business_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business.id", ondelete="CASCADE"),
        nullable=False,
    )
    business_unit_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("business_unit.id", ondelete="CASCADE"),
        nullable=True,
    )
    role_key: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("employee_role.role_key", ondelete="RESTRICT"),
        nullable=False,
        server_default="staff",
    )
    can_view_all_units: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=sa_text("false")
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa_text("true"))

    # Relationships
    user = relationship("AppUser", back_populates="employees", passive_deletes=True)
    business = relationship("Business", back_populates="employees", passive_deletes=True)
    business_unit = relationship("BusinessUnit", back_populates="employees", passive_deletes=True)

    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, role={self.role_key}, business_id={self.business_id}, unit_id={self.business_unit_id})>"
