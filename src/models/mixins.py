import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    declared_attr,
    mapped_column,
)


class Base(DeclarativeBase):
    """The base class for all SQLAlchemy models."""

    pass


class TimeStampMixin:
    """Mixin for automatically adding timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.now,
        server_default=func.now(),
        doc='Дата и время создания записи',
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.now,
        server_default=func.now(),
        onupdate=func.now(),
        doc='Дата и время последнего обновления',
    )


class CreatorMixin:
    """Mixin for adding the item creator."""

    @declared_attr
    def creator_id(cls) -> Mapped[uuid.UUID]:
        return mapped_column(
            UUID(as_uuid=True),
            ForeignKey('users.id', ondelete='RESTRICT'),
            nullable=False,
            doc='User identifier who originally created this item',
        )
