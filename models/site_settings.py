from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from . import db

SITE_SETTINGS_ID = 1


class SiteSettings(db.Model):
    """Identidad del blog editable desde el admin: una sola fila (id=1).

    Un campo a None usa el valor por defecto de ``utils.seo_helpers``.
    """

    __tablename__ = 'site_settings'

    id: Mapped[int] = mapped_column(primary_key=True, default=SITE_SETTINGS_ID)
    name: Mapped[Optional[str]] = mapped_column(String(80), nullable=True, default=None)
    description: Mapped[Optional[str]] = mapped_column(String(160), nullable=True, default=None)
    intro: Mapped[Optional[str]] = mapped_column(Text, nullable=True, default=None)
    updated_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f'<SiteSettings {self.name}>'
