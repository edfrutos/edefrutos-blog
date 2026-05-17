import secrets
from datetime import datetime, timedelta
from flask_login import UserMixin
from flask_bcrypt import generate_password_hash, check_password_hash
from . import db


class User(UserMixin, db.Model):
    """Modelo de Usuario"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)

    # Perfil
    first_name = db.Column(db.String(50), nullable=True)
    last_name = db.Column(db.String(50), nullable=True)
    avatar = db.Column(db.String(200), nullable=True)  # ruta relativa: uploads/avatars/uuid.jpg

    # Estado de la cuenta
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    # Pendiente de aprobación por un admin (False hasta que un admin apruebe)
    is_approved = db.Column(db.Boolean, default=False, nullable=False)

    # Recuperación de contraseña
    reset_token = db.Column(db.String(100), nullable=True, unique=True, index=True)
    reset_token_expires = db.Column(db.DateTime, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)

    # Relaciones
    posts = db.relationship('Post', backref='author', lazy='dynamic',
                            cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'

    # ── Contraseña ──────────────────────────────────────────────────────────

    def set_password(self, password):
        self.password_hash = generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # ── Propiedades ─────────────────────────────────────────────────────────

    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    @property
    def avatar_url(self):
        """URL pública del avatar o None si usa la inicial por defecto."""
        if self.avatar:
            return f'/static/{self.avatar}'
        return None

    @property
    def can_login(self):
        """El usuario puede iniciar sesión solo si está aprobado y activo."""
        return self.is_active and self.is_approved

    # ── Reset de contraseña ─────────────────────────────────────────────────

    def generate_reset_token(self):
        """Genera un token seguro de recuperación válido 1 hora."""
        self.reset_token = secrets.token_urlsafe(32)
        self.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
        return self.reset_token

    def verify_reset_token(self, token):
        """Devuelve True si el token es válido y no ha expirado."""
        if not self.reset_token or self.reset_token != token:
            return False
        if not self.reset_token_expires or datetime.utcnow() > self.reset_token_expires:
            return False
        return True

    def clear_reset_token(self):
        self.reset_token = None
        self.reset_token_expires = None

    # ── Serialización ───────────────────────────────────────────────────────

    def to_dict(self, include_email=False):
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
    def create_user(cls, username, email, password, **kwargs):
        """Crea un nuevo usuario. is_approved=False por defecto."""
        user = cls(username=username, email=email, **kwargs)
        user.set_password(password)
        return user
