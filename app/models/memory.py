import uuid

from datetime import datetime, timezone

from sqlalchemy import DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Memory(Base):
    __tablename__ = "memories"

    memory_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    capsule_id: Mapped[str] = mapped_column(
        String,
        nullable=False,
        index=True
    )

    contributor_id: Mapped[str] = mapped_column(
        String,
        nullable=False,
        index=True
    )

    caption: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    image_key: Mapped[str] = mapped_column(
        String,
        nullable=False,
        unique=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    