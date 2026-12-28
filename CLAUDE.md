<!-- GSD:project-start source:PROJECT.md -->
## Project

**PublicaBlog** (antes Flask Blog CMS) — Escribe una vez, publica en tu blog y envíalo a tus otros sitios.

Blog personal con CMS integrado donde las entradas se escriben en Markdown y se renderizan en HTML. Incluye panel de administración completo, sistema de autenticación con aprobación de usuarios, y capacidades de exportación a WordPress. El proyecto busca una base de código confiable y mantenible para seguir creciendo.

**Core Value:** Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

### Constraints

- **Tech Stack:** Flask + SQLAlchemy — Mantener. No migrar a otro framework.
- **Database:** SQLite para desarrollo, PostgreSQL solo si se requiere escalabilidad.
- **Python:** 3.11+ — Aprovechar type hints modernos.
- **Deployment:** Docker + Gunicorn — Mantener estrategia actual.
- **Editor:** EasyMDE — No cambiar, los usuarios ya lo conocen.
<!-- GSD:project-end -->

<!-- GSD:stack-start source:codebase/STACK.md -->
## Technology Stack

## Languages
- Python 3.11+ - Backend application (Flask web framework)
- HTML/Jinja2 - Template rendering
- Markdown - Content authoring and storage
- CSS - Styling (no framework detected, appears to use custom CSS)
- JavaScript - Frontend interactions (EasyMDE editor for Markdown)
## Runtime
- Python 3.11 (Alpine Linux 3.11 in Docker)
- System Python 3.14.3 available in development
- pip
- Lockfile: Not present (requirements.txt only)
- `.venv/` directory present (standard venv)
## Frameworks
- Flask 2.3.3+ - Web framework
- Werkzeug 2.3.7+ - WSGI utility library
- Gunicorn 21.2.0 - Production WSGI server
- Flask-SQLAlchemy 3.1.1+ - ORM and database abstraction
- Flask-Migrate 4.0.5+ - Database migrations (Alembic wrapper)
- Flask-Login 0.6.3+ - Session management
- Flask-Bcrypt 1.0.1+ - Password hashing
- Flask-JWT-Extended 4.6.0+ - JWT token handling for API
- Flask-CORS 4.0.0+ - Cross-origin resource sharing
- Flask-Mail 0.10.0+ - Email sending integration
- python-dotenv 1.0.0+ - Environment variable loading
- No test framework explicitly configured in requirements.txt
- `test_functional.py` present but runner not specified
- Docker with multi-stage Alpine-based build
- No frontend build tools (Webpack, Vite, etc.)
## Key Dependencies
- Flask 2.3.3+ - Application framework
- Flask-SQLAlchemy 3.1.1+ - Database layer
- Gunicorn 21.2.0 - Production server (binding to 0.0.0.0:5000 with 1 gthread worker, 8 threads)
- Markdown 3.5.1+ - Markdown rendering with extensions (fenced_code, tables, nl2br, attr_list)
- Pillow 10.0.0+ - Image processing for uploads
- structlog 24.1.0+ - Structured logging
- flask-log-request-id 0.10.1+ - Request ID tracking
- Flask-CORS 4.0.0+ - API access control
- Flask-JWT-Extended 4.6.0+ - API authentication
## Configuration
- Configuration via `.env` file (loaded with python-dotenv)
- `.env.example` template provided
- Configuration classes in `config/config.py`: DevelopmentConfig, ProductionConfig, TestingConfig
- Config selection via `FLASK_ENV` environment variable
- `Dockerfile` - Alpine-based production image
- `.dockerignore` - Docker build exclusions
- No docker-compose.yml (single container deployment)
- `config/config.py` - Flask configuration classes
- `.env` - Environment variables (not committed)
- `.env.example` - Environment variable template
## Platform Requirements
- Python 3.11+
- Virtual environment recommended
- SQLite (default database for development)
- Optional: Docker for containerized development
- Docker container deployment (Alpine Linux base)
- Gunicorn WSGI server with 1 gthread worker, 8 threads
- Health check endpoint at `/health` (30s interval)
- PostgreSQL or SQLite for database
- Port 5003 exposed (configurable via PORT env var)
- Non-root user execution (appuser:appgroup, UID 1001)
- Designed for Plesk Obsidian + Ubuntu + MariaDB deployment
- Deployment guide available in `DEPLOY.md`
- Systemd service configuration for Gunicorn
- Nginx reverse proxy support
<!-- GSD:stack-end -->

<!-- GSD:conventions-start source:CONVENTIONS.md -->
## Conventions

## Naming Patterns
- Snake case para módulos Python: `user.py`, `post.py`, `logging_config.py`
- Prefijo `test_` para archivos de tests: `test_functional.py`
- Prefijo de acción para scripts ejecutables: `create_admin.py`, `run_flask.sh`
- Snake case para funciones: `create_app()`, `send_approval_pending_email()`, `_seed_admin()`
- Prefijo `_` para funciones privadas/internas: `_send()`, `_mail()`, `_delete_avatar_file()`
- Nombres descriptivos que indican la acción: `generate_reset_token()`, `increment_views()`, `check_password()`
- Snake case para todas las variables: `current_user`, `reset_token`, `pending_users`
- Nombres cortos y descriptivos: `app`, `db`, `mail`, `user`, `post`
- Booleanos con prefijos `is_` o `can_`: `is_admin`, `is_active`, `is_approved`, `can_login`
- PascalCase para clases y modelos: `User`, `Post`, `Config`, `DevelopmentConfig`
- Blueprints con sufijo `_bp`: `main_bp`, `auth_bp`, `admin_bp`, `api_bp`
## Code Style
- No se detectó configuración de Prettier ni Black
- Indentación con espacios (4 espacios por nivel)
- Líneas múltiples para imports largos: Flask imports en una sola línea larga
- Líneas en blanco entre secciones lógicas con comentarios decorativos
- No se detectó configuración de linter (.flake8, .pylintrc, etc.)
- No hay enforcement automático de estilo
## Import Organization
- No se usan path aliases
- Imports relativos en modelos: `from . import db`
- Imports absolutos desde la raíz del proyecto: `from models.user import User`
## Error Handling
- Try-except en operaciones de I/O: subida de imágenes (`views/admin.py` línea 322-330)
- Try-except en envío de emails con logging pero sin bloquear el flujo (`utils/mail.py` línea 10-20)
- Validación manual de inputs con acumulación de errores en listas (`views/auth.py` línea 76-95)
- Flash messages para errores de usuario: `flash('mensaje', 'error')`
- HTTP exceptions con `abort(403)` o `abort(404)` para control de acceso
- Error handlers globales en `app.py` (líneas 87-109) que devuelven JSON para `/api/*` y HTML para el resto
## Logging
- Uso de `current_app.logger.error()` para logging de excepciones
- Ejemplo en `views/auth.py` línea 146: `current_app.logger.error(f"Error enviando reset email: {e}")`
- Ejemplo en `utils/mail.py` línea 20: `current_app.logger.error(f"Error enviando email a {recipients}: {e}")`
- No se observa logging de nivel INFO o DEBUG en el código de aplicación
- Configuración de nivel de log por entorno en `config/config.py`: `LOG_LEVEL = 'DEBUG'` (dev) o `'INFO'` (prod)
## Comments
- Separadores de secciones con comentarios decorativos (líneas de guiones): `# ── Login / Logout ───...`
- Comentarios inline para explicar valores no obvios: `# Separados por comas` en `models/post.py` línea 19
- Comentarios para clarificar intent en operaciones de archivo: `# ir al final`, `# volver al inicio` en `views/admin.py` líneas 316-318
- Comentarios para explicar lógica de seguridad: `# Siempre mostrar el mismo mensaje para no revelar si el email existe` en `views/auth.py` línea 137
- No aplica (proyecto Python)
- Docstrings en español para funciones públicas y métodos
- Formato: Una línea descriptiva simple entre `"""..."""`
- Ejemplos:
- Docstrings también en clases de modelo: `"""Modelo de Usuario"""` en `models/user.py` línea 9
## Function Design
- Funciones de views tienden a ser largas (50-100 líneas) con validación y lógica de negocio inline
- Funciones de utilidades más cortas (10-30 líneas): `utils/mail.py`
- Decoradores y helpers muy compactos (5-15 líneas)
- Uso preferente de kwargs para funciones factory: `User.create_user(username, email, password, **kwargs)`
- Request data extraída con `.get()` y valores por defecto: `request.form.get('username', '').strip()`
- Parámetros de configuración desde `current_app.config`
- Views retornan:
- Métodos de modelo retornan:
## Module Design
- Blueprints exportados directamente: `auth_bp = Blueprint('auth', __name__)`
- Extensiones (db, migrate) exportadas desde `models/__init__.py`
- No se usa `__all__` para controlar exports
- `views/__init__.py` importa y re-exporta todos los blueprints
- `models/__init__.py` inicializa extensiones y importa modelos (pero no los re-exporta)
- `utils/__init__.py` vacío (solo comentario)
## Database Patterns
- SQLAlchemy con Flask-SQLAlchemy
- Modelos heredan de `db.Model` y mixins: `class User(UserMixin, db.Model)`
- Relaciones definidas con `db.relationship()` y cascade: `cascade='all, delete-orphan'`
- Uso de `backref` para relación inversa: `backref='author'`
- Tipos explícitos: `db.String(80)`, `db.Integer`, `db.Boolean`, `db.DateTime`, `db.Text`
- Flags consistentes: `nullable=False`, `unique=True`, `index=True`, `default=value`
- Columnas opcionales con `nullable=True` y valores por defecto `None` explícitos
- Timestamps con `default=datetime.utcnow` (sin paréntesis - es un callable)
- Uso de `onupdate=datetime.utcnow` para `updated_at`
## Security Patterns
- Hash con `flask_bcrypt`: `generate_password_hash()`, `check_password_hash()`
- Nunca se almacena password en texto plano
- Método `set_password()` en modelo User encapsula el hashing
- Tokens seguros con `secrets.token_urlsafe(32)` para reset de contraseña
- Tokens con expiración: `timedelta(hours=1)`
- UUIDs para nombres de archivo únicos: `uuid.uuid4().hex`
- Flask-Login para gestión de sesiones
- Decoradores `@login_required` para rutas protegidas
- Decorador custom `@admin_required` que verifica `current_user.is_admin`
- Estado de cuenta verificado antes de login: `is_active` y `is_approved`
- Sanitización con `.strip()` en todos los inputs de formulario
- Normalización de emails con `.lower()`
- Validación de extensiones de archivo con sets: `ALLOWED_IMAGE_EXTENSIONS`
- Validación de tamaño de archivo antes de procesar
- Validación de imágenes con Pillow antes de guardar
## Configuration Management
- Cargadas con `python-dotenv` en `app.py`: `load_dotenv(override=True)`
- Accedidas con `os.environ.get('VAR', 'default')`
- Clases de configuración por entorno en `config/config.py`: `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`
- Selección de config con `config_by_name.get(config_name)`
- `SECRET_KEY` requerida para sesiones
- App passwords para Gmail SMTP
- Valores por defecto inseguros marcados como `'dev-secret-key-change-in-production'`
## Static Files and Uploads
- Carpeta base en `Config.UPLOAD_FOLDER`: `static/uploads/`
- Subcarpetas por tipo: `avatars/` para perfiles
- Validación de extensión antes de guardar
- Nombres únicos con UUID para evitar colisiones
- Redimensionamiento de imágenes con Pillow antes de guardar: max 400×400 para avatars
- Conversión a formato uniforme: JPEG para avatars
- Eliminación de archivos antiguos al subir nuevos (avatars)
- Checks de existencia antes de eliminar: `os.path.exists()` + `os.remove()`
<!-- GSD:conventions-end -->

<!-- GSD:architecture-start source:ARCHITECTURE.md -->
## Architecture

## Pattern Overview
- Application factory pattern for flexible configuration
- Blueprint-based modular organization (main, auth, admin, api)
- SQLAlchemy ORM for data persistence
- Server-side rendered templates with Jinja2
- RESTful API endpoints alongside web views
## Layers
- Purpose: Handle HTTP requests, route to business logic, render responses
- Location: `views/`
- Contains: Flask Blueprints with route handlers
- Depends on: Models, utilities, templates
- Used by: External HTTP clients, browsers
- Purpose: Domain entities, data validation, business rules
- Location: `models/`
- Contains: SQLAlchemy ORM models (User, Post)
- Depends on: Database (SQLAlchemy db instance)
- Used by: View blueprints, API handlers
- Purpose: Persist and retrieve data
- Location: SQLAlchemy abstraction via `models/__init__.py`
- Contains: Database connection, migrations
- Depends on: SQLite (development) or PostgreSQL (production)
- Used by: Models layer
- Purpose: Shared services (email, logging, import/export)
- Location: `utils/`
- Contains: Mail helpers, logging config, WXR parser
- Depends on: Configuration
- Used by: View blueprints
- Purpose: Environment-specific settings
- Location: `config/config.py`
- Contains: Config classes (Development, Production, Testing)
- Depends on: Environment variables
- Used by: Application factory
## Data Flow
- Session: Flask-Login manages user sessions via secure cookies
- Database: SQLAlchemy session with automatic transaction management
- Forms: POST data processed directly from `request.form`
## Key Abstractions
- Purpose: Modular route organization
- Examples: `views/main.py` (main_bp), `views/auth.py` (auth_bp), `views/admin.py` (admin_bp), `views/api.py` (api_bp)
- Pattern: Each blueprint groups related routes under a URL prefix
- Purpose: Database entity with business logic
- Examples: `models/user.py` (User), `models/post.py` (Post)
- Pattern: SQLAlchemy declarative models inheriting from `db.Model`
- Purpose: Create Flask app instances with different configurations
- Examples: `app.py:create_app(config_name)`
- Pattern: Function returns configured app instance
- Purpose: Protect routes with access control
- Examples: `@login_required`, `@admin_required` in `views/admin.py`
- Pattern: Wrapped decorators check user state and abort with 403 if unauthorized
## Entry Points
- Location: `app.py`
- Triggers: Direct execution (`python app.py`) or WSGI server (gunicorn)
- Responsibilities: Create Flask app, register blueprints, initialize database, seed admin user, run development server
- Location: `create_admin.py`
- Triggers: Manual execution for admin user creation
- Responsibilities: Create admin user with command-line inputs
- Location: `start.sh`, `run_flask.sh`
- Triggers: Manual execution or container startup
- Responsibilities: Set environment, activate venv, run Flask app
## Error Handling
- Route-level validation with flash messages and redirects
- Model-level validation in model methods (e.g., `User.create_user()`)
- Database rollback in 500 handler: `db.session.rollback()`
- Content-type aware responses: JSON for `/api/*`, HTML templates for web routes
- 404/403/500 handlers registered at app level in `app.py`
## Cross-Cutting Concerns
- Form validation inline in route handlers
- Model-level validation in create/update methods
- Password strength enforced in `views/auth.py:register()`
- Flask-Login with session management
- Password hashing via Flask-Bcrypt
- Token-based password reset with expiration
- User approval workflow (is_approved flag)
- Role-based: `is_admin` flag on User model
- Decorator pattern: `@admin_required` in `views/admin.py`
- Template context: `inject_pending_users()` shows admin-only data
- Flask-Mail integration via `utils/mail.py`
- Templates in `templates/email/`
- Use cases: user approval, password reset
- Markdown to HTML via custom Jinja2 filter
- Extensions: fenced_code, tables, nl2br, attr_list
- Sanitization: MarkupSafe wraps rendered HTML
- Image uploads to `static/uploads/` and `static/uploads/avatars/`
- UUID-based filenames to avoid collisions
- Pillow for image processing
- File size limits in config
- Flask-Migrate (Alembic) integration
- Migrations directory: `migrations/`
- Commands: `flask db migrate`, `flask db upgrade`
<!-- GSD:architecture-end -->

<!-- GSD:skills-start source:skills/ -->
## Project Skills

No project skills found. Add skills to any of: `.claude/skills/`, `.agents/skills/`, `.cursor/skills/`, or `.github/skills/` with a `SKILL.md` index file.
<!-- GSD:skills-end -->

<!-- GSD:workflow-start source:GSD defaults -->
## GSD Workflow Enforcement

Before using Edit, Write, or other file-changing tools, start work through a GSD command so planning artifacts and execution context stay in sync.

Use these entry points:
- `/gsd-quick` for small fixes, doc updates, and ad-hoc tasks
- `/gsd-debug` for investigation and bug fixing
- `/gsd-execute-phase` for planned phase work

Do not make direct repo edits outside a GSD workflow unless the user explicitly asks to bypass it.
<!-- GSD:workflow-end -->



<!-- GSD:profile-start -->
## Developer Profile

> Profile not yet configured. Run `/gsd-profile-user` to generate your developer profile.
> This section is managed by `generate-claude-profile` -- do not edit manually.
<!-- GSD:profile-end -->
