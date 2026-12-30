import os
import sys
from datetime import datetime
from typing import Any, cast

from dotenv import load_dotenv

# Cargar .env antes de leer cualquier variable de entorno.
# override=True hace que .env tenga prioridad sobre el entorno del sistema.
load_dotenv(override=True)
import structlog
from flask import Flask, Response, jsonify, render_template, request
from flask.typing import ResponseReturnValue
from flask_login import LoginManager, current_user
from flask_cors import CORS
from flask_log_request_id import RequestID
from flask_mail import Mail
from flask_wtf.csrf import CSRFProtect
from markupsafe import Markup
from sqlalchemy.exc import IntegrityError
from werkzeug.middleware.proxy_fix import ProxyFix

from config.config import config_by_name
from models import init_db, db
from models.user import User
from utils.ai import ai_status, get_ai_settings, init_ai
from utils.destinations.app import destinations_status, get_cipher_status, init_destinations
from utils.logging_config import get_request_id, setup_logging
from utils.rate_limit import init_rate_limit_backend
from utils.scheduling import init_scheduling
from utils.security_headers import init_security_headers
from utils.sentry_config import bind_sentry_request_context, capture_error, init_sentry

logger = structlog.get_logger(__name__)


def create_app(config_name: str | None = None) -> Flask:
    """Factory function para crear la aplicación Flask."""
    env_name = config_name or os.environ.get('FLASK_ENV')
    config_key = env_name if env_name in config_by_name else 'default'

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_key])
    app.config['ADMIN_SEED_ALLOW_DEFAULT_PASSWORD'] = (
        _admin_seed_allows_default_password(config_name)
    )

    proxy_hops = cast(int, app.config['TRUSTED_PROXY_HOPS'])
    if proxy_hops > 0:
        # IP real del visitante (límite de /contacto) y esquema https tras el proxy inverso
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=proxy_hops, x_proto=proxy_hops, x_host=0)

    setup_logging(app)
    init_ai(
        app, allow_fake=_admin_seed_allows_default_password(config_name)
    )
    init_destinations(app)
    init_sentry(app)
    init_rate_limit_backend(app)
    init_security_headers(app)
    RequestID(app)

    @app.after_request
    def add_request_id_header(response: Response) -> Response:
        request_id = get_request_id()
        if request_id:
            response.headers['X-Request-ID'] = request_id
        return response

    # Extensiones
    init_db(app)
    CORS(app, resources={r'/api/*': {'origins': '*'}})

    # Flask-Mail
    mail = Mail(app)
    app.extensions['mail'] = mail

    # Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Inicia sesión para acceder a esta página.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        return db.session.get(User, int(user_id))

    csrf = CSRFProtect(app)

    # Inyectar contador de usuarios pendientes en todas las plantillas
    @app.context_processor
    def inject_pending_users() -> dict[str, int]:
        try:
            if current_user.is_authenticated and current_user.is_admin:
                count = User.query.filter_by(is_approved=False, is_active=True).count()
                return {'pending_users_count': count}
        except Exception:
            pass
        return {'pending_users_count': 0}

    # Filtro Jinja2 para renderizar Markdown
    # attr_list permite ![alt](url){.center} → <img class="center">
    from utils.image_helpers import avif_url_for_jpeg, webp_url_for_jpeg
    from utils.url_helpers import absolute_url
    from utils.seo_helpers import (
        blog_breadcrumb_json_ld,
        blog_canonical_url,
        default_og_image_url,
        post_blogposting_json_ld,
        post_breadcrumb_json_ld,
        post_meta_description,
        post_social_image_url,
        site_listing_json_ld,
        site_listing_og_url,
        site_meta_description,
        site_meta_title,
        tag_breadcrumb_json_ld,
        tag_canonical_url,
    )
    from utils.post_search import tag_slug

    from utils.site_settings import site_intro

    # Funciones de utils/ disponibles en las plantillas con su mismo nombre.
    for template_helper in (
        webp_url_for_jpeg,
        avif_url_for_jpeg,
        absolute_url,
        post_meta_description,
        post_social_image_url,
        post_blogposting_json_ld,
        site_listing_json_ld,
        site_meta_title,
        site_meta_description,
        site_intro,
        site_listing_og_url,
        default_og_image_url,
        blog_canonical_url,
        blog_breadcrumb_json_ld,
        post_breadcrumb_json_ld,
        tag_canonical_url,
        tag_breadcrumb_json_ld,
        tag_slug,
    ):
        app.add_template_global(template_helper)

    @app.template_filter('markdown')
    def markdown_filter(text: str | None) -> Markup:
        from utils.markdown_helpers import render_post_markdown

        return Markup(render_post_markdown(text))

    from utils.date_helpers import (
        input_datetime, long_date, long_datetime, month_year, numeric_date, numeric_datetime, short_date,
    )

    for date_filter in (
        long_date, short_date, month_year, numeric_date, numeric_datetime, long_datetime, input_datetime,
    ):
        app.add_template_filter(date_filter)

    # Blueprints
    from views.main import main_bp
    from views.api import api_bp
    from views.auth import auth_bp
    from views.admin import admin_bp, admin_required

    # API JSON/CORS: endpoints programáticos sin formularios HTML del CMS
    csrf.exempt(api_bp)

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    @app.before_request
    def _sentry_request_context() -> None:
        bind_sentry_request_context()

    init_scheduling(app)

    # Inicializar DB y crear usuario admin por defecto
    with app.app_context():
        _init_database(app)
        _seed_admin(app)
        if not app.testing:
            # Con gunicorn --preload esto corre en el maestro: que los workers no
            # hereden sus conexiones abiertas (cada uno abre las suyas).
            db.engine.dispose()

    # Manejadores de error
    @app.errorhandler(403)
    def forbidden(error: object) -> ResponseReturnValue:
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Forbidden', 'status_code': 403}), 403
        return render_template('error.html', error_code=403,
                               error_message='No tienes permiso para acceder a esta página'), 403

    @app.errorhandler(429)
    def rate_limit_exceeded(error: object) -> ResponseReturnValue:
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'Too Many Requests',
                'status_code': 429,
                'message': 'Has enviado demasiados mensajes. Inténtalo de nuevo en una hora.',
            }), 429
        return render_template('errors/rate_limit.html'), 429

    @app.errorhandler(404)
    def not_found(error: object) -> ResponseReturnValue:
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Not Found', 'status_code': 404,
                            'timestamp': datetime.now().isoformat()}), 404
        return render_template('error.html', error_code=404,
                               error_message='Página no encontrada'), 404

    @app.errorhandler(500)
    def internal_error(error: object) -> ResponseReturnValue:
        logger.error(
            "internal_server_error",
            path=request.path,
            method=request.method,
            request_id=get_request_id(),
            error=str(error),
            exc_info=app.debug,
        )
        if isinstance(error, BaseException):
            capture_error(error)
        else:
            capture_error(RuntimeError(str(error)))
        db.session.rollback()
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal Server Error', 'status_code': 500,
                            'timestamp': datetime.now().isoformat()}), 500
        return render_template('error.html', error_code=500,
                               error_message='Error interno del servidor'), 500

    # Endpoints de sistema (compatibilidad con versión anterior)
    @app.route('/health')
    def health() -> ResponseReturnValue:
        """Estado del servicio; la configuración solo se detalla a un administrador."""
        try:
            db.session.execute(db.text('SELECT 1'))
            db_status = 'healthy'
        except Exception as e:
            logger.error('health_database_error', error=str(e))
            return jsonify({'status': 'unhealthy', 'database': 'unhealthy',
                            'timestamp': datetime.now().isoformat()}), 503

        from utils.mail import mail_config_status
        email_status = mail_config_status(smtp_probe=False)
        overall = 'healthy' if email_status.get('configured') else 'degraded'
        payload: dict[str, Any] = {
            'status': overall,
            'database': db_status,
            'version': app.config['APP_VERSION'],
            'timestamp': datetime.now().isoformat(),
        }
        if current_user.is_authenticated and current_user.is_admin:
            # La IA es opcional: informa de su estado sin alterar `status`.
            ai_settings = get_ai_settings()
            payload['email'] = email_status
            payload['ai'] = ai_status(ai_settings) if ai_settings else {'configured': False}
            payload['destinations'] = destinations_status(get_cipher_status())
        return jsonify(payload), 200

    @app.route('/health/email')
    @admin_required
    def health_email() -> ResponseReturnValue:
        """Comprueba configuración y, opcionalmente, login SMTP (?probe=1)."""
        from utils.mail import mail_config_status

        probe = request.args.get('probe', '').lower() in ('1', 'true', 'yes')
        email_status = mail_config_status(smtp_probe=probe)

        if not email_status.get('configured'):
            return jsonify({
                'status': 'misconfigured',
                'email': email_status,
                'timestamp': datetime.now().isoformat(),
            }), 503

        if probe and email_status.get('smtp') == 'error':
            return jsonify({
                'status': 'unhealthy',
                'email': email_status,
                'timestamp': datetime.now().isoformat(),
            }), 503

        return jsonify({
            'status': 'healthy',
            'email': email_status,
            'timestamp': datetime.now().isoformat(),
        }), 200

    @app.route('/metrics')
    @admin_required
    def metrics() -> ResponseReturnValue:
        return jsonify({
            'app': {'name': app.config['APP_NAME'], 'version': app.config['APP_VERSION']},
            'system': {'python': sys.version.split()[0], 'platform': sys.platform},
            'timestamp': datetime.now().isoformat(),
        })

    @app.route('/info')
    @admin_required
    def info() -> ResponseReturnValue:
        import importlib.metadata
        try:
            flask_version = importlib.metadata.version('flask')
        except Exception:
            flask_version = 'desconocida'
        return render_template('info.html',
                               python_version=sys.version,
                               flask_version=flask_version,
                               app_version=app.config['APP_VERSION'],
                               environment=os.environ.get('FLASK_ENV', 'development'),
                               debug_mode=app.config['DEBUG'],
                               secret_key_set=app.config['SECRET_KEY'] != 'dev-secret-key-change-in-production')

    return app


def _init_database(app: Flask) -> None:
    """Aplica migraciones Alembic en dev/prod; create_all solo en tests."""
    if app.testing:
        db.create_all()
    else:
        from flask_migrate import upgrade

        upgrade()


def _admin_seed_allows_default_password(config_name: str | None) -> bool:
    """Indica si el entorno declarado explícitamente permite sembrar 'admin123'.

    Solo cuenta development/testing pasado a create_app() o definido en
    FLASK_ENV. El fallback implícito a 'default' no cuenta, para que un
    despliegue sin FLASK_ENV (p. ej. Docker sin .env) no siembre la
    credencial pública.
    """
    env_name = config_name or os.environ.get('FLASK_ENV')
    return env_name in ('development', 'testing')


def _admin_exists() -> bool:
    return User.query.filter_by(username='admin').first() is not None


def _seed_admin(app: Flask) -> None:
    """Crea el usuario admin por defecto si no existe (aprobado y activo).

    Usa 'admin123' solo si FLASK_ENV (o create_app) declaró explícitamente
    development/testing (ADMIN_SEED_ALLOW_DEFAULT_PASSWORD). En cualquier otro
    caso, incluido FLASK_ENV sin definir, 'admin123' es un secreto público
    desde que el repo es open source: usa ADMIN_SEED_PASSWORD y, si no está
    definida, no crea el admin (avisa en el log sin exponer ninguna
    contraseña; el admin se crea con create_admin.py).
    """
    if _admin_exists():
        return

    seed_password = os.environ.get('ADMIN_SEED_PASSWORD')
    if not seed_password:
        cfg = cast(dict[str, Any], app.config)
        if cfg.get('ADMIN_SEED_ALLOW_DEFAULT_PASSWORD', False):
            seed_password = 'admin123'
        else:
            logger.warning(
                'admin_seed_skipped',
                message=(
                    'ADMIN_SEED_PASSWORD no definida fuera de dev/testing explícito; '
                    'no se crea el admin por defecto. Define ADMIN_SEED_PASSWORD '
                    'y reinicia, o crea un admin con: python create_admin.py'
                ),
            )
            return

    admin = User.create_user(
        username='admin',
        email='admin@example.com',
        password=seed_password,
        first_name='Admin',
        is_admin=True,
        is_approved=True,
        is_active=True,
    )
    db.session.add(admin)
    try:
        db.session.commit()
    except IntegrityError:
        # Otro proceso (otro worker de Gunicorn sin --preload) lo creó entre la
        # comprobación y el commit: el admin ya existe, que es lo que se quería.
        db.session.rollback()
        logger.info('admin_seed_concurrent', message='El admin ya lo había creado otro proceso.')


# Punto de entrada
app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5003))
    host = os.environ.get('HOST', '0.0.0.0')
    print(f"🚀 PublicaBlog arrancando en http://{host}:{port}")
    app.run(host=host, port=port, debug=cast(bool, app.config['DEBUG']))
