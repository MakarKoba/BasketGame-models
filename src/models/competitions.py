from datetime import date
from enum import Enum as PyEnum
from typing import TYPE_CHECKING, List

from sqlalchemy import (
    Date,
    Enum,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.mixins import Base, CreatorMixin, TimeStampMixin

if TYPE_CHECKING:
    from models.handbook import Organization, SportHall
    from models.users import User


class Gender(str, PyEnum):
    """Gender categories for teams and competitions."""

    BOYS = 'Юноши'
    GIRLS = 'Девушки'
    MALE = 'Мужчины'
    FEMALE = 'Женщины'


class RequestStatus(str, PyEnum):
    """Statuses for managing team participation requests."""

    PENDING = 'pending'
    APPROVE = 'approve'
    REJECT = 'reject'


class CompetitionLevels(str, PyEnum):
    """Skill or administrative levels of competition events."""

    LOW = 'Начальный'
    MIDDLE = 'Средний'
    HIGH = 'Высокий'


class StaffRole(str, PyEnum):
    """Roles for organization staff members."""

    REPRESENTATIVE = 'representative'
    COACH = 'coach'


class CompetitionStatus(str, PyEnum):
    """Lifecycle statuses for a competition event."""

    PUBLIC = 'public'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'
    ARCHIVE = 'archive'


class AgeGroup(TimeStampMixin, Base):
    """Age categories for standardizing tournament eligibility."""

    __tablename__ = 'age_groups'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the age group',
    )
    birth_year: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
        unique=True,
        doc='Birth year of the age category (e.g., 2012)',
    )
    competitions: Mapped[List['Competition']] = relationship(
        back_populates='age_group'
    )
    teams: Mapped[List['Team']] = relationship(back_populates='age_group')

    def __str__(self) -> str:
        return f'{self.birth_year} год рождения'


class Document(CreatorMixin, TimeStampMixin, Base):
    """Official rules, regulations, and tournament document files."""

    __tablename__ = 'documents'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the document',
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, doc='Display name of the document or file'
    )
    url: Mapped[str] = mapped_column(
        String(255), nullable=False, doc='Download link to the file storage'
    )


class Competition(CreatorMixin, TimeStampMixin, Base):
    """Tournament configs accepting team registration applications."""

    __tablename__ = 'competitions'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the competition',
    )
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Full title of the tournament',
    )
    short_title: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        doc='Shortened title for dashboards',
    )
    gender: Mapped[Gender] = mapped_column(
        String(7),
        nullable=False,
        doc='Target gender bracket restriction',
    )
    age_group_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('age_groups.id', ondelete='RESTRICT'),
        doc='Target age group bracket restriction',
    )
    level: Mapped[CompetitionLevels] = mapped_column(
        String(9),
        nullable=False,
        doc='Qualification level of the tournament',
    )
    start_at: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        doc='Tournament start date',
    )
    end_at: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        doc='Tournament end date',
    )
    additional_information: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc='Extra notes or descriptions markdown texts',
    )
    teams_count: Mapped[int] = mapped_column(
        SmallInteger,
        default=0,
        server_default=text('0'),
        doc='Counter of successfully registered teams',
    )
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('organizations.id', ondelete='RESTRICT'),
        nullable=False,
        doc='Host organization managing the tournament',
    )
    representative_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('staff.id', ondelete='RESTRICT'),
        nullable=False,
        doc='Staff member ID responsible for the competition',
    )
    sport_hall_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('sport_halls.id', ondelete='RESTRICT'),
        nullable=False,
        doc='Primary venue location allocated for matches',
    )
    document_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('documents.id', ondelete='SET NULL'),
        nullable=True,
        doc='Identifier of the tournament regulation file',
    )
    status: Mapped[CompetitionStatus] = mapped_column(
        Enum(CompetitionStatus, name='competition_status'),
        nullable=False,
        default=CompetitionStatus.PUBLIC,
        doc='Current stage status of the tournament lifecycle',
    )

    age_group: Mapped['AgeGroup | None'] = relationship(
        back_populates='competitions',
        lazy='selectin',
    )
    organization: Mapped['Organization'] = relationship(
        back_populates='competitions',
    )
    representative: Mapped['Staff'] = relationship(
        back_populates='competitions',
    )
    sport_hall: Mapped['SportHall'] = relationship(
        back_populates='competitions',
    )
    creator: Mapped['User'] = relationship(
        back_populates='created_competitions',
    )
    participation_requests: Mapped['ParticipationRequest'] = relationship(
        back_populates='competition',
    )

    __table_args__ = (
        Index('ix_competition_org_id', 'organization_id'),
        Index('ix_competition_hall_id', 'sport_hall_id'),
        Index('ix_competition_age_id', 'age_group_id'),
    )

    def __str__(self) -> str:
        age = f'{self.age_group.birth_year}  г.р.' if self.age_group else ''
        return (
            f'{self.short_title} - {self.gender} {age}'
        )


class Team(CreatorMixin, TimeStampMixin, Base):
    """Sports teams bound permanently to structured schools."""

    __tablename__ = 'teams'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the team',
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Public team name',
    )
    gender: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        doc='Target gender category (Юноши, Девушки, Мужчины, Женщины)',
    )
    age_group_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('age_groups.id', ondelete='RESTRICT'),
        nullable=True,
        doc='Target age group bracket restriction (null for adult teams)',
    )
    coach_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('staff.id', ondelete='RESTRICT'),
        nullable=False,
        doc='Staff ID of the assigned head coach',
    )
    organization_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('organizations.id', ondelete='CASCADE'),
        nullable=False,
        doc='Sports club school parent entity ID',
    )

    age_group: Mapped['AgeGroup | None'] = relationship(
        back_populates='teams',
        lazy='selectin',
    )
    coach: Mapped['Staff'] = relationship(
        back_populates='teams'
    )
    organization: Mapped['Organization | None'] = relationship(
        back_populates='teams'
    )
    participation_requests: Mapped['ParticipationRequest'] = relationship(
        back_populates='team'
    )
    creator: Mapped['User'] = relationship(
        back_populates='created_teams',
    )

    __table_args__ = (
        Index('ix_team_organization_id', 'organization_id'),
        Index('ix_team_age_group_id', 'age_group_id'),
        Index('ix_team_coach_id', 'coach_id'),
    )

    def __str__(self) -> str:
        age = f'{self.age_group.birth_year}  г.р.' if self.age_group else ''
        return f'{self.name} - {self.gender} {age}'


class ParticipationRequest(CreatorMixin, TimeStampMixin, Base):
    """Application and invitation entity linking teams to competitions."""

    __tablename__ = 'participation_requests'

    competition_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('competitions.id', ondelete='CASCADE'),
        primary_key=True,
        doc='Target competition application link',
    )
    team_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('teams.id', ondelete='CASCADE'),
        primary_key=True,
        doc='Applicant team entity link',
    )
    request_status: Mapped[RequestStatus] = mapped_column(
        Enum(RequestStatus, name='request_status'),
        nullable=False,
        default=RequestStatus.PENDING,
        doc='Current moderation review status state',
    )

    competition: Mapped[Competition] = relationship(
        back_populates='participation_requests',
        lazy='selectin',
    )
    team: Mapped[Team] = relationship(
        back_populates='participation_requests',
        lazy='selectin',
    )
    creator: Mapped['User'] = relationship(
        back_populates='created_requests',
    )

    def __str__(self) -> str:
        return f'{self.competition.title} - {self.team.name}'


class Staff(CreatorMixin, TimeStampMixin, Base):
    """Representatives and coaches attached to organizations."""

    __tablename__ = 'staff'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the staff member',
    )
    last_name: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        doc='Last name',
    )
    first_name: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        doc='First name',
    )
    middle_name: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
        doc='Middle name (patronymic)',
    )
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Contact email',
    )
    phone: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        doc='Contact phone number',
    )
    role: Mapped[StaffRole] = mapped_column(
        Enum(StaffRole, name='staff_role'),
        nullable=False,
        doc='Staff role (representative or coach)',
    )

    organizations: Mapped[List['Organization']] = relationship(
        back_populates='representative',
    )
    competitions: Mapped[List['Competition']] = relationship(
        back_populates='representative',
    )
    teams: Mapped[List['Team']] = relationship(
        back_populates='coach',
    )

    __table_args__ = (
        Index('ix_staff_role', 'role'),
    )

    def __str__(self) -> str:
        return f'{self.last_name} {self.first_name} - {self.email}'
