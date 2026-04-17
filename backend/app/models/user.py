"""
app/models/user.py
"""
from enum import Enum as PyEnum
from datetime import datetime
from sqlalchemy import String, Boolean, Enum, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class UserRole(str, PyEnum):
    ADMIN  = "admin"
    VIEWER = "viewer"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    email:             Mapped[str]  = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password:   Mapped[str]  = mapped_column(String(255), nullable=False)
    full_name:         Mapped[str]  = mapped_column(String(150), nullable=False)
    role:              Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.VIEWER, nullable=False)
    is_active:         Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Bloqueo por intentos fallidos
    failed_attempts:   Mapped[int]  = mapped_column(Integer, default=0, nullable=False)
    locked_until:      Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_login:        Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Recuperación de contraseña
    reset_token:       Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    reset_token_exp:   Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
