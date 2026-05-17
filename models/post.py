from datetime import datetime
from . import db

class Post(db.Model):
    """Modelo de Post/Artículo"""
    __tablename__ = 'posts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.String(500), nullable=True)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    
    # Estado del post
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)
    
    # Metadatos
    tags = db.Column(db.String(200), nullable=True)  # Separados por comas
    view_count = db.Column(db.Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    published_at = db.Column(db.DateTime, nullable=True)
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    def __repr__(self):
        return f'<Post {self.title}>'
    
    def publish(self):
        """Publicar el post"""
        self.is_published = True
        self.published_at = datetime.utcnow()
    
    def unpublish(self):
        """Despublicar el post"""
        self.is_published = False
        self.published_at = None
    
    @property
    def tag_list(self):
        """Lista de tags"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []
    
    def increment_views(self):
        """Incrementar contador de vistas"""
        self.view_count += 1
        db.session.commit()
    
    def to_dict(self, include_content=False):
        """Convertir a diccionario para API"""
        data = {
            'id': self.id,
            'title': self.title,
            'summary': self.summary,
            'slug': self.slug,
            'is_published': self.is_published,
            'is_featured': self.is_featured,
            'tags': self.tag_list,
            'view_count': self.view_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'author': self.author.to_dict() if self.author else None
        }
        if include_content:
            data['content'] = self.content
        return data
    
    @classmethod
    def create_slug(cls, title):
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
