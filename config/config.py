"""Configuración de la aplicación por entornos (desarrollo, producción, testing)"""
import os
from datetime import timedelta


class Config:
    """Configuración base"""
    SECRET_KEY = (
        os.environ.get('SECRET_KEY')
        or 'dev-secret-key-change-in-production'
    )
    _db_url = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'
    # SQLAlchemy moderno: postgresql:// en lugar del antiguo postgres://
    SQLALCHEMY_DATABASE_URI = _db_url.replace(
        'postgres://', 'postgresql://', 1
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-string'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)

    # Flask-Mail — por defecto Gmail con App Password (587 + STARTTLS).
    # Para SMTPS en el 465 (p. ej. el Postfix de Plesk): MAIL_USE_SSL=true y
    # MAIL_USE_TLS=false.
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get(
        'MAIL_USE_TLS', 'true'
    ).lower() in ['true', 'on', '1']
    MAIL_USE_SSL = os.environ.get(
        'MAIL_USE_SSL', 'false'
    ).lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    _mail_password = os.environ.get('MAIL_PASSWORD')
    MAIL_PASSWORD = (
        _mail_password.replace(' ', '') if _mail_password else None
    )
    MAIL_DEFAULT_SENDER = (
        os.environ.get('MAIL_DEFAULT_SENDER')
        or os.environ.get('MAIL_USERNAME')
    )
    MAIL_MAX_EMAILS = None
    MAIL_ASCII_ATTACHMENTS = False

    # Application settings
    APP_NAME = 'PublicaBlog'
    APP_TAGLINE = 'Escribe una vez, publica en tu blog y envíalo a tus otros sitios.'
    APP_VERSION = '2.14.0'
    ASSET_VERSION = os.environ.get('ASSET_VERSION', '13')
    # URL pública del sitio (sin barra final) — meta OG/Twitter y crawlers
    SITE_URL = os.environ.get(
        'SITE_URL', 'http://localhost:5003'
    ).strip().rstrip('/')
    # Proxies inversos de confianza delante de la app (Nginx de Plesk = 1): de ellos se
    # acepta X-Forwarded-For/Proto. Con 0 se ignoran, porque las podría falsear el cliente.
    TRUSTED_PROXY_HOPS = int(os.environ.get('TRUSTED_PROXY_HOPS') or 0)
    DEFAULT_OG_IMAGE = 'images/og-default.jpg'
    DEFAULT_PORT = 5003
    # Zona horaria de las fechas visibles y de la publicación programada
    SITE_TIMEZONE = os.environ.get('SITE_TIMEZONE') or 'Europe/Madrid'

    # Alta pública de cuentas. Cerrada, solo entran las que crea o invita un administrador.
    REGISTRATION_ENABLED = os.environ.get(
        'REGISTRATION_ENABLED', 'false'
    ).lower() in ['true', 'on', '1']

    # Pagination
    POSTS_PER_PAGE = 10

    # Upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'static',
        'uploads',
    )
    UPLOAD_MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB por imagen
    # Objetivo de peso tras optimización Pillow (REQ IMG-04: <200KB)
    UPLOAD_OPTIMIZED_MAX_BYTES = 200_000
    ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'webp'}

    # Destinatario del formulario de contacto (por defecto: cuenta SMTP)
    ADMIN_EMAIL = (
        os.environ.get('ADMIN_EMAIL')
        or os.environ.get('MAIL_USERNAME')
    )

    # IA (opcional). Se validan en utils/ai/config.py: un valor erróneo
    # desactiva la IA con un aviso, nunca impide arrancar el blog.
    AI_PROVIDER = os.environ.get('AI_PROVIDER', 'anthropic')  # anthropic | none | fake
    AI_MODEL = os.environ.get('AI_MODEL', 'claude-opus-5-5')
    AI_EFFORT = os.environ.get('AI_EFFORT', 'medium')  # low | medium | high | xhigh | max
    ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')
    AI_TIMEOUT = os.environ.get('AI_TIMEOUT')  # segundos (120 por defecto)
    AI_MAX_RETRIES = os.environ.get('AI_MAX_RETRIES')  # 2 por defecto
    AI_FALLBACKS = os.environ.get('AI_FALLBACKS', 'true')
    AI_MAX_TOKENS_TEXT = os.environ.get('AI_MAX_TOKENS_TEXT')  # 64000
    AI_MAX_TOKENS_STRUCTURED = os.environ.get('AI_MAX_TOKENS_STRUCTURED')  # 16000
    # Peticiones de IA por administrador y hora (borradores y asistente)
    AI_RATE_LIMIT_PER_HOUR = os.environ.get('AI_RATE_LIMIT_PER_HOUR')  # 20

    # Destinos externos (WordPress). Sin clave Fernet válida, quedan desactivados.
    DESTINATION_SECRET_KEY = os.environ.get('DESTINATION_SECRET_KEY')
    DESTINATION_HTTP_TIMEOUT = os.environ.get('DESTINATION_HTTP_TIMEOUT')  # segundos (10)


class DevelopmentConfig(Config):
    """Configuración de desarrollo"""
    DEBUG = True
    TESTING = False
    LOG_LEVEL = 'DEBUG'
    WTF_CSRF_SSL_STRICT = False


class ProductionConfig(Config):
    """Configuración de producción"""
    DEBUG = False
    TESTING = False
    LOG_LEVEL = 'INFO'
    TRUSTED_PROXY_HOPS = int(os.environ.get('TRUSTED_PROXY_HOPS') or 1)

    # Seguridad adicional para producción
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class TestingConfig(Config):
    """Configuración para tests"""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    ADMIN_EMAIL = 'contact-admin@localhost'
    SITE_URL = 'https://test.example.com'
    TRUSTED_PROXY_HOPS = 0
    REGISTRATION_ENABLED = False
    # Ningún test llama a la IA real: los que la necesitan usan FakeProvider
    AI_PROVIDER = 'none'
    ANTHROPIC_API_KEY = None
    # Los tests que usan destinos ponen su propia clave y un cliente HTTP simulado
    DESTINATION_SECRET_KEY = None


config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
