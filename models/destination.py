from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from . import db

if TYPE_CHECKING:
    from models.post_send import PostSend

DESTINATION_WORDPRESS = 'wordpress'


class Destination(db.Model):
    """Sitio externo al que se puede enviar contenido (DEST-01).

    ``credential_encrypted`` guarda la contraseña de aplicación cifrada con Fernet
    (``utils.destinations.crypto``); nunca se guarda ni se muestra en claro.
    """

    __tablename__ = 'destinations'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    base_url: Mapped[str] = mapped_column(String(255), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False, default=DESTINATION_WORDPRESS)
    username: Mapped[str] = mapped_column(String(100), nullable=False)
    credential_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    default_status: Mapped[str] = mapped_column(String(20), nullable=False, default='draft')
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)
    # Lo último que se eligió al enviar: no repetir en el texto la imagen destacada
    omit_repeated_image: Mapped[bool] = mapped_column(
        nullable=False, default=True, server_default=true()
    )

    # Sin uso: la IA siempre usa la configuración global (retiradas del formulario en v2.2).
    # Se conservan para no borrar columnas en una migración.
    ai_provider: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, default=None)
    ai_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, default=None)

    # Última prueba de conexión
    last_check_at: Mapped[Optional[datetime]] = mapped_column(nullable=True, default=None)
    last_check_code: Mapped[Optional[str]] = mapped_column(String(30), nullable=True, default=None)
    last_check_message: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, default=None)

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Historial de envíos (fase 47); se borra con el destino
    sends: Mapped[list[PostSend]] = relationship(
        back_populates='destination', cascade='all, delete-orphan'
    )

    def __init__(
        self,
        *,
        name: str,
        base_url: str,
        username: str,
        credential_encrypted: str,
        default_status: str = 'draft',
        is_active: bool = True,
    ) -> None:
        super().__init__()
        self.name = name
        self.base_url = base_url
        self.kind = DESTINATION_WORDPRESS
        self.username = username
        self.credential_encrypted = credential_encrypted
        self.default_status = default_status
        self.is_active = is_active

    def __repr__(self) -> str:
        # Sin credencial (ni cifrada) para que no acabe en logs ni trazas
        return f'<Destination {self.id} {self.base_url}>'

    @property
    def last_check_ok(self) -> bool | None:
        if self.last_check_code is None:
            return None
        return self.last_check_code == 'ok'

    def record_check(self, code: str, message: str) -> None:
        self.last_check_at = datetime.now(timezone.utc)
        self.last_check_code = code[:30]
        self.last_check_message = message[:500]
