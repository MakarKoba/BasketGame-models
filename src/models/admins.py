import enum
import uuid

from sqlalchemy import Enum, String, Uuid, text
from sqlalchemy.orm import Mapped, mapped_column

from models.mixins import Base, TimeStampMixin


class AdminRole(str, enum.Enum):
    """Enumeration of administrator authorization roles."""

    REGULAR = 'regular'
    MODERATOR = 'moderator'
    ADMIN = 'admin'


class AdminBase(Base, TimeStampMixin):
    __abstract__ = True


class Admins(AdminBase):
    __tablename__ = 'admins'

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text('gen_random_uuid()'),
        doc='Уникальный идентификатор пользователя',
    )
    email: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        doc='Электронная почта пользователя',
    )
    password_hash: Mapped[str] = mapped_column(
        String(128),
        doc='Хэш пароля',
    )
    role: Mapped[AdminRole] = mapped_column(
        Enum(AdminRole),
        default=AdminRole.REGULAR,
        server_default=text("'REGULAR'"),
        doc='Роль администратора и уровень доступа',
    )

    def __str__(self) -> str:
        return f'{self.email} - {self.role}'
