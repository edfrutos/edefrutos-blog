# BLACKBOX.md — Contexto instruccional del proyecto

> Archivo de contexto para sesiones de IA (Blackbox, Copilot, etc.)
> Última actualización: mayo 2026

---

## 1. Visión general del proyecto

**edefrutos-blog v2.1.0** es un blog personal CMS completo construido con Flask. Incluye editor Markdown enriquecido, gestión de usuarios con aprobación, subida de imágenes, avatares de perfil y exportación a WordPress.

- **Repositorio**: `https://github.com/edfrutos/edefrutos-blog`
- **Puerto local**: `5003`
- **Entorno objetivo**: macOS (desarrollo) + Plesk/Ubuntu + MariaDB (producción)
- **Guía de despliegue**: `DEPLOY.md`

---

## 2. Stack tecnológico

| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.11 |
| Framework web | Flask 3.x (factory pattern) |
| ORM | Flask-SQLAlchemy + Flask-Migrate |
| Auth | Flask-Login + Flask-Bcrypt |
| Email | Flask-Mail (Gmail App Password) |
| Editor | EasyMDE (Markdown con vista previa) |
| Imágenes | Pillow (validación, redimensionado) |
| Servidor WSGI | Gunicorn 21.2.0 |
| BD desarrollo | SQLite (`instance/app.db`) |
| BD producción | MariaDB |
| CORS | Flask-CORS |
| Variables de entorno | python-dotenv (`load_dotenv(override=True)`) |

---

## 3. Estructura del proyecto

```
edefrutos-blog/
├── app.py                  # Punto de entrada — factory create_app()
├── app_simple.py           # Versión mínima de referencia (no activa)
├── app_complex.py          # Versión de referencia avanzada (no activa)
├── create_admin.py         # Script CLI interactivo para crear admins
├── test_functional.py      # Batería de 29 tests funcionales
├── requirements.txt        # Dependencias Python
├── Dockerfile              # Imagen Alpine, Gunicorn, usuario no-root
├── DEPLOY.md               # Guía de despliegue Plesk + Ubuntu + MariaDB
├── .env                    # Variables locales (NO subir a git)
├── .env.example            # Plantilla de variables de entorno
├── .gitallowed             # Falsos positivos de git-secrets
├── start.sh / run_flask.sh # Scripts de arranque
│
├── config/
│   └── config.py           # DevelopmentConfig, ProductionConfig, TestingConfig
│
├── models/
│   ├── __init__.py         # init_db() — SQLAlchemy + Migrate
│   ├── user.py             # User: auth, avatar, aprobación, reset token
│   └── post.py             # Post: Markdown, slug, tags, vistas, publicación
│
├── views/
│   ├── __init__.py
│   ├── main.py             # / → /blog, /post/<slug>
│   ├── auth.py             # login, logout, register, profile, reset password
│   ├── admin.py            # dashboard, CRUD posts, usuarios, upload-image, WXR
│   └── api.py              # API REST pública
│
├── utils/
│   ├── mail.py             # send_approval_pending_email, send_reset_email, etc.
│   ├── wxr.py              # Generador XML WXR para WordPress
│   └── logging_config.py   # structlog
│
├── static/
│   └── uploads/            # Imágenes subidas desde el editor
│       └── avatars/        # Fotos de perfil de usuarios
│
└── templates/
    ├── base.html           # Layout: navbar con avatar dropdown, flash messages
    ├── blog.html / post_detail.html / index.html / info.html / error.html
    ├── auth/
    │   ├── login.html / register.html / pending.html
    │   ├── forgot_password.html / reset_password.html
    │   └── profile.html    # Perfil: datos + avatar (upload, preview, eliminar)
    ├── admin/
    │   ├── dashboard.html  # Lista de posts con acciones
    │   ├── post_form.html  # Editor EasyMDE con subida de imágenes
    │   ├── users.html      # Tabla de usuarios con filtros
    │   ├── user_edit.html  # Edición completa de usuario
    │   └── export.html     # Exportación WXR
    └── email/
        ├── approval_pending.html / approved.html / rejected.html
        └── reset_password.html
```

---

## 4. Endpoints completos

### Públicos
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Redirige a `/blog` |
| GET | `/blog` | Listado de posts con paginación |
| GET | `/post/<slug>` | Post individual |
| GET | `/health` | Health check JSON (DB incluida) |
| GET | `/metrics` | Métricas del sistema JSON |
| GET | `/info` | Info técnica HTML |
| GET | `/api/status` | Estado API JSON |
| GET | `/api/posts` | Lista posts publicados (paginación, filtro tag) |
| GET | `/api/posts/<slug>` | Post individual con contenido |

### Auth (`/auth/`)
| Método | Ruta | Descripción |
|---|---|---|
| GET/POST | `/auth/login` | Login (redirige si ya autenticado) |
| GET | `/auth/logout` | Logout |
| GET/POST | `/auth/register` | Registro (queda pendiente) |
| GET | `/auth/pending` | Página "cuenta pendiente" |
| GET/POST | `/auth/forgot-password` | Solicitar reset |
| GET/POST | `/auth/reset-password/<token>` | Resetear contraseña |
| GET/POST | `/auth/profile` | Perfil: datos + avatar (`@login_required`) |
| POST | `/auth/profile/delete-avatar` | Eliminar avatar (`@login_required`) |

### Admin (`/admin/`) — `@admin_required`
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/admin/` | Dashboard de posts |
| GET/POST | `/admin/post/new` | Crear post |
| GET/POST | `/admin/post/<id>/edit` | Editar post |
| POST | `/admin/post/<id>/delete` | Eliminar post |
| POST | `/admin/post/<id>/toggle` | Publicar/despublicar |
| POST | `/admin/upload-image` | Subir imagen (EasyMDE) → JSON `{data:{filePath}}` |
| GET | `/admin/users` | Lista usuarios (filtros: all/pending/active/inactive) |
| GET/POST | `/admin/users/<id>/edit` | Edición completa de usuario |
| POST | `/admin/users/<id>/approve` | Aprobar usuario |
| POST | `/admin/users/<id>/reject` | Rechazar/desactivar usuario |
| POST | `/admin/users/<id>/toggle-admin` | Cambiar rol admin |
| POST | `/admin/users/<id>/delete` | Eliminar usuario |
| GET | `/admin/export` | Página de exportación WXR |
| GET | `/admin/export/download` | Descargar XML WXR |

---

## 5. Modelos de datos

### User (`users`)
| Campo | Tipo | Notas |
|---|---|---|
| `id` | Integer PK | |
| `username` | String(80) unique | índice |
| `email` | String(120) unique | índice |
| `password_hash` | String(128) | bcrypt |
| `first_name` | String(50) nullable | |
| `last_name` | String(50) nullable | |
| `avatar` | String(200) nullable | ruta relativa `uploads/avatars/uuid.jpg` |
| `is_active` | Boolean | default True |
| `is_admin` | Boolean | default False |
| `is_approved` | Boolean | default False — requiere aprobación admin |
| `reset_token` | String(100) nullable unique | |
| `reset_token_expires` | DateTime nullable | válido 1 hora |
| `created_at` / `updated_at` / `last_login` | DateTime | |

**Propiedades**: `full_name`, `avatar_url`, `can_login`
**Métodos**: `set_password()`, `check_password()`, `generate_reset_token()`, `verify_reset_token()`, `create_user()` (classmethod)

### Post (`posts`)
| Campo | Tipo | Notas |
|---|---|---|
| `id` | Integer PK | |
| `title` | String(200) | |
| `content` | Text | Markdown |
| `summary` | String(500) nullable | |
| `slug` | String(100) unique | índice, auto-generado |
| `is_published` | Boolean | default False |
| `is_featured` | Boolean | default False |
| `tags` | String(200) nullable | separadas por comas |
| `view_count` | Integer | default 0 |
| `user_id` | FK → users.id | |
| `created_at` / `updated_at` / `published_at` | DateTime | |

**Propiedades**: `tag_list`
**Métodos**: `publish()`, `unpublish()`, `increment_views()`, `create_slug()` (classmethod)

---

## 6. Variables de entorno (`.env`)

```dotenv
FLASK_ENV=development          # development | production | testing
FLASK_DEBUG=True               # False en producción
SECRET_KEY=<hex-64-chars>      # python -c "import secrets; print(secrets.token_hex(32))"
JWT_SECRET_KEY=<hex-64-chars>
DATABASE_URL=sqlite:///app.db  # producción: mysql+pymysql://user:pass@localhost/db
HOST=0.0.0.0
PORT=5003
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=tu@gmail.com
MAIL_PASSWORD=apppassword16chars
MAIL_DEFAULT_SENDER=tu@gmail.com
```

---

## 7. Subida de imágenes

### En posts (editor EasyMDE)
- Botón 📤 en la barra → selector de ficheros → `POST /admin/upload-image`
- Validación: extensión (jpg/png/gif/webp), tamaño (máx 5 MB), integridad Pillow
- Guardado: `static/uploads/<uuid>.jpg`
- Respuesta JSON: `{"data": {"filePath": "/static/uploads/abc.jpg"}}`

### Maquetación en Markdown
```markdown
![alt](url){.left}    # flota izquierda, texto rodea (45% ancho)
![alt](url){.right}   # flota derecha, texto rodea (45% ancho)
![alt](url){.center}  # centrada sin texto alrededor (80% ancho)
![alt](url){.full}    # ancho completo (100%)
```
Procesado por la extensión `attr_list` de Python-Markdown.

### Avatares de usuario
- `POST /auth/profile` con `multipart/form-data` campo `avatar`
- Validación: extensión, tamaño (máx 2 MB), integridad Pillow
- Redimensionado automático a máx 400×400px → guardado como JPEG
- Guardado: `static/uploads/avatars/<uuid>.jpg`
- `POST /auth/profile/delete-avatar` → elimina fichero y limpia BD

---

## 8. Tests funcionales

```bash
.venv/bin/python test_functional.py
# Resultado: 29/29 tests pasados ✅
```

Cubre: login, páginas públicas, panel admin, CRUD posts, API REST, upload imágenes, avatares, validaciones, errores 404, protección de rutas y logout.

---

## 9. Comandos habituales

```bash
# Arrancar en desarrollo
.venv/bin/python app.py

# Ejecutar tests
.venv/bin/python test_functional.py

# Crear admin adicional
.venv/bin/python create_admin.py

# Backup local
tar --exclude='.venv' --exclude='__pycache__' --exclude='.git' \
    --exclude='instance' --exclude='.env' \
    -czf ~/Backups/edefrutos-blog-$(date +%Y%m%d).tar.gz .
```

---

## 10. Estado actual

| Área | Estado |
|---|---|
| Tests funcionales | ✅ 29/29 (`test_functional.py`) |
| Editor Markdown | ✅ EasyMDE con subida de imágenes y maquetación |
| Avatares de usuario | ✅ Upload, preview, redimensionado, eliminación |
| Perfil de usuario | ✅ Edición de datos + contraseña + avatar |
| Edición de usuarios (admin) | ✅ Completa con roles y estado |
| Migraciones Flask-Migrate | ⚠️ Configurado pero se usa `db.create_all()` + ALTER manual |
| GitHub Actions CI/CD | ❌ Pendiente |
| Tests unitarios (pytest) | ❌ Solo tests funcionales por ahora |

---

## 11. Convenciones

- **Idioma del código**: inglés (variables, funciones, comentarios)
- **Idioma de mensajes de usuario**: español
- **Respuestas API**: JSON con `timestamp` ISO 8601
- **Errores**: JSON si ruta empieza por `/api/`, HTML en caso contrario
- **Commits**: `--no-verify` necesario (git-secrets con falsos positivos documentados en `.gitallowed`)
- **Seguridad**: nunca exponer `SECRET_KEY` ni credenciales en logs o respuestas
