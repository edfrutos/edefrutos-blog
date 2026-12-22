from __future__ import annotations

import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional, TYPE_CHECKING
from flask import current_app
from flask_login import UserMixin

if TYPE_CHECKING:
    from models.post import Post
from flask_bcrypt import generate_password_hash, check_password_hash
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from . import db


class User(UserMixin, db.Model):
    """Modelo de Usuario"""
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)

    # Perfil
    first_name: Mapped[Optional[str]] = mapped_column(String(50), default=None)
    last_name: Mapped[Optional[str]] = mapped_column(String(50), default=None)
    avatar: Mapped[Optional[str]] = mapped_column(String(200), default=None)  # ruta relativa: uploads/avatars/uuid.jpg

    # Estado de la cuenta
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    is_admin: Mapped[bool] = mapped_column(default=False, nullable=False)
    # Pendiente de aprobación por un admin (False hasta que un admin apruebe)
    is_approved: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Recuperación de contraseña
    reset_token: Mapped[Optional[str]] = mapped_column(String(100), unique=True, index=True, default=None)
    reset_token_expires: Mapped[Optional[datetime]] = mapped_column(default=None)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    last_login: Mapped[Optional[datetime]] = mapped_column(default=None)

    # Relaciones
    posts: Mapped[list[Post]] = relationship(back_populates='author', lazy='dynamic',
                            cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'

    # ── Contraseña ──────────────────────────────────────────────────────────

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password).decode('utf-8')

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    # ── Propiedades ─────────────────────────────────────────────────────────

    @property
    def full_name(self) -> str:
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    @property
    def avatar_url(self) -> str | None:
        """URL pública del avatar o None si no hay fichero en disco."""
        if not self.avatar:
            return None
        stored = self.avatar.strip().lstrip('/').removeprefix('static/')
        if not stored.startswith('uploads/'):
            stored = f'uploads/avatars/{stored}'
        full_path = os.path.join(current_app.root_path, 'static', stored)
        if os.path.isfile(full_path):
            return f'/static/{stored}'
        return None

    @property
    def can_login(self) -> bool:
        """El usuario puede iniciar sesión solo si está aprobado y activo."""
        return self.is_active and self.is_approved

    # ── Reset de contraseña ─────────────────────────────────────────────────

    def generate_reset_token(self, hours: int = 1) -> str:
        """Genera un token seguro para fijar contraseña, válido `hours` horas (1 por defecto)."""
        token = secrets.token_urlsafe(32)
        self.reset_token = token
        self.reset_token_expires = datetime.now(timezone.utc) + timedelta(hours=hours)
        return token

    def verify_reset_token(self, token: str) -> bool:
        """Devuelve True si el token es válido y no ha expirado."""
        if not self.reset_token or self.reset_token != token:
            return False
        if not self.reset_token_expires:
            return False
        expires = self.reset_token_expires
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > expires:
            return False
        return True

    def clear_reset_token(self) -> None:
        self.reset_token = None
        self.reset_token_expires = None

    # ── Serialización ───────────────────────────────────────────────────────

    def to_dict(self, include_email: bool = False) -> dict[str, Any]:
        data = {
            'id': self.id,
            'username': self.username,
            'full_name': self.full_name,
            'is_active': self.is_active,
            'is_approved': self.is_approved,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None,
        }
        if include_email:
            data['email'] = self.email
        return data

    # ── Factory ─────────────────────────────────────────────────────────────

    @classmethod
    def create_user(cls, username: str, email: str, password: str, **kwargs: Any) -> User:
        """Crea un nuevo usuario. is_approved=False por defecto."""
        user = cls()
        user.username = username
        user.email = email
        for key, value in kwargs.items():
            setattr(user, key, value)
        user.set_password(password)
        return user
