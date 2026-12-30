"""Publicación programada de entradas.

No hay ningún proceso en segundo plano: antes de atender cada petición se publican las
entradas cuya hora ha llegado. Como el blog solo se ve a través de peticiones, nadie
puede notar la diferencia; además, el HEALTHCHECK de Docker hace una cada 30 segundos.
"""

from __future__ import annotations

from datetime import datetime, timezone

import structlog
from flask import Flask, request
from sqlalchemy import select, update
from sqlalchemy.exc import SQLAlchemyError

from models import db
from models.post import Post
from utils.date_helpers import site_timezone

logger = structlog.get_logger(__name__)


class ScheduleError(ValueError):
    """Fecha de programación no válida; ``message`` se puede enseñar al autor."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def utc_now() -> datetime:
    """Hora actual en UTC sin zona, como se guarda en la base de datos."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def parse_schedule(raw: str) -> datetime:
    """Convierte el valor de un ``datetime-local`` (hora del blog) a UTC sin zona."""
    if not raw.strip():
        raise ScheduleError('Elige el día y la hora de publicación.')
    try:
        local = datetime.fromisoformat(raw.strip()).replace(tzinfo=site_timezone())
        value = local.astimezone(timezone.utc).replace(tzinfo=None)
    except (ValueError, OverflowError):
        raise ScheduleError('La fecha de publicación no es válida.') from None
    if value <= utc_now():
        raise ScheduleError('La fecha de publicación ya ha pasado: elige una futura.')
    return value


def publish_due_posts() -> int:
    """Publica las entradas cuya hora ha llegado, con la fecha elegida; devuelve cuántas."""
    due = (Post.scheduled_at <= utc_now(), Post.is_published.is_(False))
    ids = db.session.scalars(select(Post.id).where(*due)).all()
    if not ids:
        return 0
    db.session.execute(
        update(Post)
        .where(Post.id.in_(ids), *due)
        .values(
            is_published=True,
            published_at=Post.scheduled_at,
            updated_at=Post.scheduled_at,
            scheduled_at=None,
        )
        .execution_options(synchronize_session=False)
    )
    db.session.commit()
    logger.info('scheduled_posts_published', post_ids=list(ids))
    return len(ids)


def init_scheduling(app: Flask) -> None:
    """Publica lo pendiente antes de cada petición, salvo las de ficheros estáticos."""

    @app.before_request
    def _publish_due_posts() -> None:
        if request.endpoint == 'static':
            return
        try:
            publish_due_posts()
        except SQLAlchemyError as exc:
            # La página se sirve igual; se reintenta en la siguiente petición.
            db.session.rollback()
            logger.error('scheduled_publish_failed', error=str(exc))
