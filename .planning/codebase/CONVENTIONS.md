# Coding Conventions

**Analysis Date:** 2026-05-20

## Naming Patterns

**Files:**
- Snake case para módulos Python: `user.py`, `post.py`, `logging_config.py`
- Prefijo `test_` para archivos de tests: `test_functional.py`
- Prefijo de acción para scripts ejecutables: `create_admin.py`, `run_flask.sh`

**Functions:**
- Snake case para funciones: `create_app()`, `send_approval_pending_email()`, `_seed_admin()`
- Prefijo `_` para funciones privadas/internas: `_send()`, `_mail()`, `_delete_avatar_file()`
- Nombres descriptivos que indican la acción: `generate_reset_token()`, `increment_views()`, `check_password()`

**Variables:**
- Snake case para todas las variables: `current_user`, `reset_token`, `pending_users`
- Nombres cortos y descriptivos: `app`, `db`, `mail`, `user`, `post`
- Booleanos con prefijos `is_` o `can_`: `is_admin`, `is_active`, `is_approved`, `can_login`

**Types:**
- PascalCase para clases y modelos: `User`, `Post`, `Config`, `DevelopmentConfig`
- Blueprints con sufijo `_bp`: `main_bp`, `auth_bp`, `admin_bp`, `api_bp`

## Code Style

**Formatting:**
- No se detectó configuración de Prettier ni Black
- Indentación con espacios (4 espacios por nivel)
- Líneas múltiples para imports largos: Flask imports en una sola línea larga
- Líneas en blanco entre secciones lógicas con comentarios decorativos

**Linting:**
- No se detectó configuración de linter (.flake8, .pylintrc, etc.)
- No hay enforcement automático de estilo

## Import Organization

**Order:**
1. Librerías estándar de Python: `os`, `sys`, `secrets`, `datetime`, `uuid`
2. Paquetes de terceros: `flask`, `flask_login`, `flask_sqlalchemy`, `Pillow`
3. Imports locales relativos: `from . import db`, `from models import db`
4. Imports locales absolutos: `from models.user import User`, `from utils.mail import send_email`

**Ejemplo típico en `views/admin.py`:**
```python
import os
import uuid
from datetime import datetime
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, request, flash, abort, jsonify, current_app
from flask_login import login_required, current_user
from models import db
from models.post import Post
from models.user import User
```

**Path Aliases:**
- No se usan path aliases
- Imports relativos en modelos: `from . import db`
- Imports absolutos desde la raíz del proyecto: `from models.user import User`

## Error Handling

**Patterns:**
- Try-except en operaciones de I/O: subida de imágenes (`views/admin.py` línea 322-330)
- Try-except en envío de emails con logging pero sin bloquear el flujo (`utils/mail.py` línea 10-20)
- Validación manual de inputs con acumulación de errores en listas (`views/auth.py` línea 76-95)
- Flash messages para errores de usuario: `flash('mensaje', 'error')`
- HTTP exceptions con `abort(403)` o `abort(404)` para control de acceso
- Error handlers globales en `app.py` (líneas 87-109) que devuelven JSON para `/api/*` y HTML para el resto

**Ejemplo de validación:**
```python
errors = []
if not username or len(username) < 3:
    errors.append('El nombre de usuario debe tener al menos 3 caracteres.')
if not email or '@' not in email:
    errors.append('Introduce un email válido.')
if errors:
    for e in errors:
        flash(e, 'error')
    return render_template('auth/register.html', form_data=request.form)
```

## Logging

**Framework:** `structlog` (configurado en `utils/logging_config.py`)

**Patterns:**
- Uso de `current_app.logger.error()` para logging de excepciones
- Ejemplo en `views/auth.py` línea 146: `current_app.logger.error(f"Error enviando reset email: {e}")`
- Ejemplo en `utils/mail.py` línea 20: `current_app.logger.error(f"Error enviando email a {recipients}: {e}")`
- No se observa logging de nivel INFO o DEBUG en el código de aplicación
- Configuración de nivel de log por entorno en `config/config.py`: `LOG_LEVEL = 'DEBUG'` (dev) o `'INFO'` (prod)

## Comments

**When to Comment:**
- Separadores de secciones con comentarios decorativos (líneas de guiones): `# ── Login / Logout ───...`
- Comentarios inline para explicar valores no obvios: `# Separados por comas` en `models/post.py` línea 19
- Comentarios para clarificar intent en operaciones de archivo: `# ir al final`, `# volver al inicio` en `views/admin.py` líneas 316-318
- Comentarios para explicar lógica de seguridad: `# Siempre mostrar el mismo mensaje para no revelar si el email existe` en `views/auth.py` línea 137

**JSDoc/TSDoc:**
- No aplica (proyecto Python)

**Docstrings:**
- Docstrings en español para funciones públicas y métodos
- Formato: Una línea descriptiva simple entre `"""..."""`
- Ejemplos:
  - `"""Crea un nuevo usuario. is_approved=False por defecto."""` en `models/user.py` línea 114
  - `"""Genera un token seguro de recuperación válido 1 hora."""` en `models/user.py` línea 76
  - `"""Decorador: requiere usuario autenticado y con is_admin=True."""` en `views/admin.py` línea 15
- Docstrings también en clases de modelo: `"""Modelo de Usuario"""` en `models/user.py` línea 9

## Function Design

**Size:**
- Funciones de views tienden a ser largas (50-100 líneas) con validación y lógica de negocio inline
- Funciones de utilidades más cortas (10-30 líneas): `utils/mail.py`
- Decoradores y helpers muy compactos (5-15 líneas)

**Parameters:**
- Uso preferente de kwargs para funciones factory: `User.create_user(username, email, password, **kwargs)`
- Request data extraída con `.get()` y valores por defecto: `request.form.get('username', '').strip()`
- Parámetros de configuración desde `current_app.config`

**Return Values:**
- Views retornan:
  - `render_template()` para HTML
  - `redirect(url_for())` para redirecciones
  - `jsonify()` para API responses
  - Tuplas `(response, status_code)` para códigos HTTP explícitos
- Métodos de modelo retornan:
  - Diccionarios con `to_dict()` para serialización
  - Booleanos para validaciones
  - Strings para tokens y slugs
  - `self` para métodos mutadores encadenables

## Module Design

**Exports:**
- Blueprints exportados directamente: `auth_bp = Blueprint('auth', __name__)`
- Extensiones (db, migrate) exportadas desde `models/__init__.py`
- No se usa `__all__` para controlar exports

**Barrel Files:**
- `views/__init__.py` importa y re-exporta todos los blueprints
- `models/__init__.py` inicializa extensiones y importa modelos (pero no los re-exporta)
- `utils/__init__.py` vacío (solo comentario)

## Database Patterns

**ORM:**
- SQLAlchemy con Flask-SQLAlchemy
- Modelos heredan de `db.Model` y mixins: `class User(UserMixin, db.Model)`
- Relaciones definidas con `db.relationship()` y cascade: `cascade='all, delete-orphan'`
- Uso de `backref` para relación inversa: `backref='author'`

**Column Definitions:**
- Tipos explícitos: `db.String(80)`, `db.Integer`, `db.Boolean`, `db.DateTime`, `db.Text`
- Flags consistentes: `nullable=False`, `unique=True`, `index=True`, `default=value`
- Columnas opcionales con `nullable=True` y valores por defecto `None` explícitos
- Timestamps con `default=datetime.utcnow` (sin paréntesis - es un callable)
- Uso de `onupdate=datetime.utcnow` para `updated_at`

## Security Patterns

**Password Handling:**
- Hash con `flask_bcrypt`: `generate_password_hash()`, `check_password_hash()`
- Nunca se almacena password en texto plano
- Método `set_password()` en modelo User encapsula el hashing

**Token Generation:**
- Tokens seguros con `secrets.token_urlsafe(32)` para reset de contraseña
- Tokens con expiración: `timedelta(hours=1)`
- UUIDs para nombres de archivo únicos: `uuid.uuid4().hex`

**Authentication:**
- Flask-Login para gestión de sesiones
- Decoradores `@login_required` para rutas protegidas
- Decorador custom `@admin_required` que verifica `current_user.is_admin`
- Estado de cuenta verificado antes de login: `is_active` y `is_approved`

**Input Validation:**
- Sanitización con `.strip()` en todos los inputs de formulario
- Normalización de emails con `.lower()`
- Validación de extensiones de archivo con sets: `ALLOWED_IMAGE_EXTENSIONS`
- Validación de tamaño de archivo antes de procesar
- Validación de imágenes con Pillow antes de guardar

## Configuration Management

**Environment Variables:**
- Cargadas con `python-dotenv` en `app.py`: `load_dotenv(override=True)`
- Accedidas con `os.environ.get('VAR', 'default')`
- Clases de configuración por entorno en `config/config.py`: `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`
- Selección de config con `config_by_name.get(config_name)`

**Secrets:**
- `SECRET_KEY` requerida para sesiones
- App passwords para Gmail SMTP
- Valores por defecto inseguros marcados como `'dev-secret-key-change-in-production'`

## Static Files and Uploads

**Upload Handling:**
- Carpeta base en `Config.UPLOAD_FOLDER`: `static/uploads/`
- Subcarpetas por tipo: `avatars/` para perfiles
- Validación de extensión antes de guardar
- Nombres únicos con UUID para evitar colisiones
- Redimensionamiento de imágenes con Pillow antes de guardar: max 400×400 para avatars
- Conversión a formato uniforme: JPEG para avatars

**File Management:**
- Eliminación de archivos antiguos al subir nuevos (avatars)
- Checks de existencia antes de eliminar: `os.path.exists()` + `os.remove()`

---

*Convention analysis: 2026-05-20*
