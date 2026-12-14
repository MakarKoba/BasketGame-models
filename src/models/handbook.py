import uuid
from typing import TYPE_CHECKING, List

from sqlalchemy import (
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.mixins import Base, CreatorMixin, TimeStampMixin

if TYPE_CHECKING:
    from models.competitions import Competition, Staff, Team
    from models.users import User


class Region(TimeStampMixin, Base):
    """Geographical regions reference table."""

    __tablename__ = 'regions'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the region',
    )
    name: Mapped[str] = mapped_column(
        String(255), nullable=False, doc='Official name of the region'
    )
    cities: Mapped[List['City']] = relationship(back_populates='region')

    def __str__(self) -> str:
        return self.name


class City(TimeStampMixin, Base):
    """City reference table."""

    __tablename__ = 'cities'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the city',
    )
    name: Mapped[str] = mapped_column(
        String(128), nullable=False, doc='Name of the city'
    )
    region_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('regions.id', ondelete='RESTRICT'),
        nullable=False,
        doc='Identifier of the associated region',
    )
    region: Mapped['Region'] = relationship(back_populates='cities')
    sporthalls: Mapped[List['SportHall']] = relationship(back_populates='city')
    organizations: Mapped[List['Organization']] = relationship(
        back_populates='city'
    )

    __table_args__ = (Index('ix_cities_region_id', 'region_id'),)

    def __str__(self) -> str:
        return self.name


class Organization(CreatorMixin, TimeStampMixin, Base):
    """Sports clubs, schools, or athletic corporate entities."""

    __tablename__ = 'organizations'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the organization',
    )
    short_name: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        doc='Abbreviated name of the organization',
    )
    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Full legal name of the organization',
    )
    address: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Physical/legal address',
    )
    city_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('cities.id', ondelete='RESTRICT'),
        nullable=False,
        doc='City where the organization is based',
    )
    representative_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('staff.id', ondelete='RESTRICT'),
        nullable=False,
        doc='Staff ID of the organization representative',
    )

    city: Mapped['City'] = relationship(
        back_populates='organizations',
        lazy='selectin',
    )
    representative: Mapped['Staff'] = relationship(
        back_populates='organizations',
        foreign_keys=[representative_id],
    )
    creator: Mapped['User'] = relationship(
        back_populates='created_organizations',
        foreign_keys='Organization.creator_id',
    )
    competitions: Mapped[List['Competition']] = relationship(
        back_populates='organization',
    )
    teams: Mapped[List['Team']] = relationship(
        back_populates='organization',
    )

    def __str__(self) -> str:
        return f'{self.short_name} ({self.city.name})'


class SportHall(CreatorMixin, TimeStampMixin, Base):
    """Physical athletic venues and courts where matches take place."""

    __tablename__ = 'sport_halls'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc='Unique identifier of the sports hall',
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Public name of the venue',
    )
    address: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc='Physical address of the venue',
    )
    city_id: Mapped[int] = mapped_column(
        ForeignKey('cities.id', ondelete='RESTRICT'),
        doc='City where the sports hall is located',
    )
    city: Mapped['City'] = relationship(
        back_populates='sporthalls',
        lazy='selectin',
    )
    creator: Mapped['User'] = relationship(
        back_populates='created_sporthalls'
    )
    competitions: Mapped[List['Competition']] = relationship(
        back_populates='sport_hall'
    )

    __table_args__ = (Index('ix_sport_halls_city_id', 'city_id'),)\

    def __str__(self) -> str:
        return f'{self.name} ({self.city.name})'
