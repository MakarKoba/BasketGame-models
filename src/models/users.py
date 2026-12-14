import uuid
from typing import TYPE_CHECKING, List

from sqlalchemy import Boolean, String, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.mixins import Base, TimeStampMixin

if TYPE_CHECKING:
    from models.competitions import (
        Competition,
        Organization,
        ParticipationRequest,
        SportHall,
        Team
    )


class User(TimeStampMixin, Base):
    """System users table holding profiles for coaches and representatives."""

    __tablename__ = 'users'

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc='Global unique identifier of the user',
    )
    email: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False,
        doc='User email address used for login',
    )
    phone_number: Mapped[str | None] = mapped_column(
        String(12),
        nullable=True,
        doc='Contact phone number',
    )
    first_name: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        doc='User first name',
    )
    last_name: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        doc='User last name',
    )
    second_name: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        doc='User patronymic or middle name',
    )
    hash_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Hashed user password',
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text('false'),
        doc='User activity status indicator',
    )
    is_terms_agreed: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text('true'),
        doc='Availability of signed terms and consents',
    )
    is_blocked: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text('false'),
        doc='User block status indicator',
    )
    is_onboarded: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text('false'),
        doc='User profile completeness flag',
    )
    created_sporthalls: Mapped[List['SportHall']] = relationship(
        back_populates='creator'
    )
    created_organizations: Mapped[List['Organization']] = relationship(
        back_populates='creator', foreign_keys='Organization.creator_id'
    )
    created_competitions: Mapped[List['Competition']] = relationship(
        back_populates='creator', foreign_keys='Competition.creator_id'
    )
    created_teams: Mapped[List['Team']] = relationship(
        back_populates='creator', foreign_keys='Team.creator_id'
    )
    created_requests: Mapped[List['ParticipationRequest']] = relationship(
        back_populates='creator',
        foreign_keys='ParticipationRequest.creator_id'
    )

    def __str__(self) -> str:
        return f'{self.last_name} {self.first_name} - {self.email}'
