import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import CITEXT, UUID
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from booking_system.models.base import Model

if TYPE_CHECKING:
    from booking_system.models.business.business_unit import BusinessUnit


class Business(Model):
    """
    Business entity representing a tenant in the booking system.
    """

    __tablename__ = "business"
    __table_args__ = {"comment": "Tenant-level business entity."}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, comment="Business ID"
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False, comment="Business name")
    email: Mapped[Optional[str]] = mapped_column(
        CITEXT, nullable=True, index=True, comment="Contact email"
    )
    phone_number: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, comment="Optional contact number"
    )

    # Relationships
    units: Mapped[List["BusinessUnit"]] = relationship(
        back_populates="business",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Business(id={self.id}, name={self.name})>"

    @classmethod
    def factory(cls) -> "Business":
        from faker import Faker

        faker = Faker()
        return cls(
            name=f"{faker.company()}",
            email=faker.unique.company_email(),
            phone_number=faker.msisdn()[:20],
        )

    @classmethod
    def seed(cls, db: Session, count: int = 10) -> None:
        for _ in range(count):
            db.add(cls.factory())
        db.commit()
