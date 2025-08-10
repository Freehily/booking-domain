import uuid
from typing import TYPE_CHECKING

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel

if TYPE_CHECKING:
    from booking_system.models.app_user import AppUser


class Pet(BaseModel):
    """
    A pet owned by an app user.
    """

    __tablename__ = "pet"
    __table_args__ = (
        sa.Index("ix_pet_owner", "owner_id"),
        sa.UniqueConstraint("owner_id", "name", name="uq_pet_owner_name"),
        sa.CheckConstraint("char_length(name) > 0", name="ck_pet_name_nonempty"),
        {"comment": "Pets owned by app users."},
    )

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Unique identifier for the pet.",
    )

    owner_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        sa.ForeignKey("app_user.id", ondelete="CASCADE"),
        nullable=False,
        comment="Owner (FK → app_user.id).",
    )

    name: Mapped[str] = mapped_column(
        sa.String(80),
        nullable=False,
        comment="Name of the pet.",
    )

    species: Mapped[str] = mapped_column(
        sa.String(32),
        nullable=False,
        server_default="dog",
        comment="Species (e.g., dog, cat).",
    )

    breed: Mapped[str | None] = mapped_column(
        sa.String(80),
        comment="Breed of the pet.",
    )

    notes: Mapped[str | None] = mapped_column(
        sa.Text,
        comment="Free-form notes about the pet.",
    )

    # Relationships
    owner: Mapped["AppUser"] = relationship(
        "AppUser",
        back_populates="pets",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Pet(id={self.id}, owner_id={self.owner_id}, name={self.name}, species={self.species})>"
