from datetime import UTC, datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from config.database import Base


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        unique=True,
    )
    image_file: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        default=None,
    )

    password: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    date_created: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )

    date_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    posts: Mapped[list['Post']] = relationship(  # noqa: F821
        back_populates='author',
        cascade='all, delete-orphan'
    )

    def __str__(self) -> str:
        return self.username

    @property
    def image_path(self) -> str:
        if self.image_file:
            return f'/media/profile_pics/{self.image_file}'
        return '/static/profile_pics/default.jpg'
