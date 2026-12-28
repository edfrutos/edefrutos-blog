from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from . import db

if TYPE_CHECKING:
    from models.destination import Destination
    from models.post import Post

SEND_OK = 'ok'
SEND_ERROR = 'error'


class PostSend(db.Model):
    """Un intento de envío de una entrada a un destino (SEND-03).

    Se guarda cada intento; el último correcto con ``remote_id`` indica qué entrada
    remota actualizar al reenviar.
    """

    __tablename__ = 'post_sends'

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey('posts.id', ondelete='CASCADE'), nullable=False, index=True)
    destination_id: Mapped[int] = mapped_column(
        ForeignKey('destinations.id', ondelete='CASCADE'), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(10), nullable=False)  # ok | error
    code: Mapped[str] = mapped_column(String(30), nullable=False)
    action: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, default=None)  # created | updated
    message: Mapped[str] = mapped_column(String(1000), nullable=False, default='')
    remote_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, default=None)
    remote_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, default=None)
    remote_status: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, default=None)
    sent_by: Mapped[Optional[str]] = mapped_column(String(80), nullable=True, default=None)
    # Huella de lo enviado (utils.destinations.sync); nula en envíos anteriores a la 2.10.0
    content_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc), nullable=False)

    post: Mapped[Post] = relationship(back_populates='sends')
    destination: Mapped[Destination] = relationship(back_populates='sends')

    def __init__(
        self,
        *,
        post_id: int,
        destination_id: int,
        status: str,
        code: str,
        message: str,
        action: str | None = None,
        remote_id: int | None = None,
        remote_url: str | None = None,
        remote_status: str | None = None,
        sent_by: str | None = None,
        content_hash: str | None = None,
    ) -> None:
        super().__init__()
        self.post_id = post_id
        self.destination_id = destination_id
        self.status = status
        self.code = code[:30]
        self.message = message[:1000]
        self.action = action
        self.remote_id = remote_id
        self.remote_url = remote_url
        self.remote_status = remote_status
        self.sent_by = sent_by
        self.content_hash = content_hash

    def __repr__(self) -> str:
        return f'<PostSend post={self.post_id} destination={self.destination_id} {self.status}>'

    @property
    def ok(self) -> bool:
        return self.status == SEND_OK


def last_remote_id(post_id: int, destination_id: int) -> int | None:
    """ID remoto del último envío correcto de la entrada a ese destino."""
    row = (
        db.session.query(PostSend)
        .filter(
            PostSend.post_id == post_id,
            PostSend.destination_id == destination_id,
            PostSend.status == SEND_OK,
            PostSend.remote_id.is_not(None),
        )
        .order_by(PostSend.created_at.desc(), PostSend.id.desc())
        .first()
    )
    return row.remote_id if row is not None else None
