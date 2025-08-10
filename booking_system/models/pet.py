# pet.py
import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from booking_system.models.base import BaseModel


class Pet(BaseModel):
    __tablename__ = "pet"
    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), sa.ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(sa.String(80), nullable=False)
    species: Mapped[str] = mapped_column(sa.String(32), nullable=False, server_default="dog")
    breed: Mapped[str | None] = mapped_column(sa.String(80))
    notes: Mapped[str | None] = mapped_column(sa.Text)

    owner = relationship("AppUser", back_populates="pets")

    def __repr__(self) -> str:
        return f"<Pet(id={self.id}, name={self.name}, species={self.species})>"
