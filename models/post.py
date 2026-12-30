from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from models.post_send import PostSend
    from models.user import User
from sqlalchemy import String, Text, ForeignKey, update
from utils.markdown_helpers import extract_first_markdown_image_url, resolve_public_media_url
from . import db

# Valores de Post.ai_assistance (None = escrita sin IA)
AI_GENERATED = 'generated'  # borrador creado por la IA (fase 44)
AI_ASSISTED = 'assisted'  # escrita por una persona con ayuda de la IA (fase 45)


class Post(db.Model):
    """Modelo de Post/Artículo"""
    __tablename__ = 'posts'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(String(500), default=None)
    _manual_featured_image_url: Mapped[Optional[str]] = mapped_column(
        "featured_image_url", String(500), nullable=True, default=None
    )
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    
    # Estado del post
    is_published: Mapped[bool] = mapped_column(default=False, nullable=False)
    is_featured: Mapped[bool] = mapped_column(default=False, nullable=False)
    
    # Metadatos
    tags: Mapped[Optional[str]] = mapped_column(String(200), default=None)  # Separados por comas
    view_count: Mapped[int] = mapped_column(default=0, nullable=False)
    ai_assistance: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, default=None)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(default=None)
    # Publicación programada, en UTC sin zona; None = sin programar (utils/scheduling.py)
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(default=None, index=True)
    
    # Foreign Keys
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)
    
    # Relaciones
    author: Mapped[User] = relationship(back_populates="posts")
    # Historial de envíos a destinos (fase 47); se borra con la entrada
    sends: Mapped[list[PostSend]] = relationship(
        back_populates="post", cascade="all, delete-orphan"
    )
    
    def __init__(
        self,
        *,
        title: str,
        content: str,
        slug: str,
        user_id: int,
        summary: str | None = None,
        tags: str | None = None,
        ai_assistance: str | None = None,
    ) -> None:
        super().__init__()
        self.title = title
        self.content = content
        self.slug = slug
        self.user_id = user_id
        self.summary = summary
        self.tags = tags
        self.ai_assistance = ai_assistance

    def __repr__(self):
        return f'<Post {self.title}>'
    
    def publish(self) -> None:
        """Publicar el post"""
        self.is_published = True
        self.published_at = datetime.now(timezone.utc)
        self.scheduled_at = None
    
    def unpublish(self) -> None:
        """Despublicar el post"""
        self.is_published = False
        self.published_at = None
        self.scheduled_at = None
    
    @property
    def tag_list(self) -> list[str]:
        """Lista de tags"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []

    @property
    def featured_image_url(self) -> str | None:
        """URL efectiva de imagen destacada: manual en BD o primera del Markdown."""
        if self._manual_featured_image_url:
            return resolve_public_media_url(self._manual_featured_image_url)
        return resolve_public_media_url(extract_first_markdown_image_url(self.content))

    @featured_image_url.setter
    def featured_image_url(self, value: str | None) -> None:
        """Asigna la URL manual de imagen destacada."""
        self._manual_featured_image_url = value
    
    def increment_views(self) -> None:
        """Suma una vista sin tocar ``updated_at``: leer no es modificar la entrada."""
        db.session.execute(
            update(Post)
            .where(Post.id == self.id)
            .values(view_count=Post.view_count + 1, updated_at=Post.updated_at)
        )
        db.session.commit()
    
    def to_dict(self, include_content: bool = False) -> dict[str, Any]:
        """Convertir a diccionario para API"""
        data = {
            'id': self.id,
            'title': self.title,
            'summary': self.summary,
            'featured_image_url': self.featured_image_url,
            'slug': self.slug,
            'is_published': self.is_published,
            'is_featured': self.is_featured,
            'tags': self.tag_list,
            'view_count': self.view_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'published_at': self.published_at.isoformat() if self.published_at else None,
            # Es una API pública: ni usuario, ni rol, ni último acceso
            'author': {'full_name': self.author.full_name} if self.author else None
        }
        if include_content:
            data['content'] = self.content
        return data
    
    @classmethod
    def create_slug(cls, title: str) -> str:
        """Crear slug único desde el título"""
        import re
        # Crear slug base
        slug = re.sub(r'[^\w\s-]', '', title.lower())
        slug = re.sub(r'[\s_-]+', '-', slug)
        slug = slug.strip('-')
        
        # Asegurar que sea único
        original_slug = slug
        counter = 1
        while cls.query.filter_by(slug=slug).first():
            slug = f"{original_slug}-{counter}"
            counter += 1
        
        return slug
