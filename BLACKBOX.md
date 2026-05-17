# BLACKBOX.md — Contexto instruccional del proyecto

> Archivo generado automáticamente para uso como contexto en sesiones de IA.
> Última actualización: mayo 2026

---

## 1. Visión general del proyecto

**edefrutos-blog v2.1.0** es una aplicación web de gestión de proyectos construida con Flask y empaquetada con Docker. Sirve como plantilla de producción y ejemplo de buenas prácticas para aplicaciones Python dockerizadas.

- **Imagen pública**: `edefrutos/edefrutos-blog:latest` (Docker Hub)
- **Puerto interno Docker**: `5000` (Gunicorn) → expuesto en `5003` por defecto
- **Entorno objetivo**: macOS (desarrollo local) + Docker (producción)

---

## 2. Stack tecnológico

| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.11 |
| Framework web | Flask 2.x |
| Servidor WSGI | Gunicorn 21.2.0 (2 workers) |
| Contenedor | Docker (base `python:3.11-alpine`) |
| CORS | Flask-CORS 4.0.0 |
| Variables de entorno | python-dotenv 1.0.0 |
| ORM (versión compleja) | Flask-SQLAlchemy + SQLite / PostgreSQL |
| Auth (versión compleja) | Flask-Login + Flask-Bcrypt + Flask-JWT-Extended |
| Métricas (versión compleja) | prometheus-flask-exporter |
| Logging (versión compleja) | structlog |

---

## 3. Estructura del proyecto

```
edefrutos-blog/
├── app.py                  # Punto de entrada PRINCIPAL (versión simple/producción actual)
├── app_simple.py           # Versión mínima de referencia
├── app_complex.py          # Versión avanzada con factory pattern, DB, auth, Prometheus
├── requirements.txt        # Dependencias mínimas (Flask, Gunicorn, CORS, dotenv)
├── Dockerfile              # Imagen Alpine, usuario no-root, Gunicorn
├── .env.example            # Plantilla de variables de entorno
├── start.sh                # Script de inicio: busca puerto libre desde 5003
├── run_flask.sh            # Script avanzado con más opciones
├── config/
│   └── config.py           # Clases Config: base, Development, Production, Testing
├── models/
│   ├── __init__.py         # Inicialización de SQLAlchemy (init_db)
│   ├── user.py             # Modelo User (UserMixin, bcrypt, to_dict, relaciones)
│   └── post.py             # Modelo Post (publicación, relación con User)
├── views/
│   ├── __init__.py         # Registro de blueprints: api_bp, auth_bp, admin_bp
│   └── main.py             # Blueprint principal (main_bp)
├── utils/
│   └── logging_config.py   # Configuración de structlog
├── templates/
│   ├── base.html           # Plantilla base Jinja2
│   ├── index.html          # Página principal
│   ├── info.html           # Info del sistema
│   └── error.html          # Página de error (404/500)
├── static/                 # Assets estáticos (CSS, JS, imágenes)
├── migrations/             # Migraciones Flask-Migrate (si se activan)
└── tests/                  # Directorio de tests (actualmente vacío)
```

---

## 4. Puntos de entrada: cuál usar y cuándo

| Archivo | Cuándo usarlo |
|---|---|
| `app.py` | **Producción actual** — versión simple, sin DB, sin auth. Es lo que ejecuta Docker. |
| `app_simple.py` | Referencia mínima o prototipado rápido |
| `app_complex.py` | Base para evolucionar hacia una app completa con DB, auth y métricas |

> **Importante**: el `Dockerfile` apunta a `app:app` (es decir, `app.py`). Si se cambia al modo complejo, hay que actualizar el CMD del Dockerfile.

---

## 5. Endpoints disponibles (app.py — versión activa)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Página principal (HTML) |
| GET | `/info` | Info del sistema (HTML) |
| GET | `/health` | Health check para Docker (JSON) |
| GET | `/metrics` | Métricas básicas (JSON) |
| GET | `/api/status` | Estado de la API (JSON) |
| GET/POST | `/api/data` | Endpoint de datos genérico (JSON) |

---

## 6. Variables de entorno

Copiar `.env.example` a `.env` y ajustar:

```bash
FLASK_DEBUG=False          # True solo en desarrollo local
SECRET_KEY=<clave-segura>  # Cambiar siempre en producción
HOST=0.0.0.0
PORT=5000                  # Puerto interno Gunicorn
```

Variables adicionales para `app_complex.py`:
```bash
FLASK_ENV=development|production|testing
DATABASE_URL=sqlite:///app.db   # o postgresql://...
JWT_SECRET_KEY=<clave-jwt>
MAIL_SERVER=smtp.example.com
MAIL_PORT=587
MAIL_USERNAME=...
MAIL_PASSWORD=...
```

---

## 7. Comandos de desarrollo y operación

### Desarrollo local (sin Docker)
```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar en modo desarrollo
FLASK_DEBUG=True python app.py
```

### Docker — construcción y ejecución
```bash
# Construir imagen local
docker build -t edefrutos-blog .

# Ejecutar contenedor
docker run -d -p 5003:5000 --name edefrutos-blog edefrutos-blog

# Usar imagen de Docker Hub
docker run -d -p 5003:5000 --name edefrutos-blog edefrutos/edefrutos-blog:latest

# Con variables de entorno personalizadas
docker run -d -p 5003:5000 \
  -e FLASK_DEBUG=True \
  -e SECRET_KEY=mi-clave \
  --name edefrutos-blog edefrutos/edefrutos-blog:latest
```

### Script de inicio automático
```bash
./start.sh   # Detecta puerto libre desde 5003, limpia contenedor anterior y arranca
```

### Gestión del contenedor
```bash
docker ps                        # Ver contenedores activos
docker logs edefrutos-blog            # Ver logs
docker stop edefrutos-blog            # Parar
docker stop edefrutos-blog && docker rm edefrutos-blog  # Parar y eliminar
```

### Verificación rápida
```bash
curl http://localhost:5003/health
curl http://localhost:5003/api/status
```

---

## 8. Configuración (config/config.py)

Patrón de clases de configuración:

```
Config (base)
├── DevelopmentConfig  → DEBUG=True, LOG_LEVEL=DEBUG
├── ProductionConfig   → DEBUG=False, cookies seguras
└── TestingConfig      → TESTING=True, DB en memoria, CSRF desactivado
```

Se selecciona mediante `FLASK_ENV` o pasando el nombre a `create_app(config_name)`.

---

## 9. Modelos de datos (app_complex.py)

### User
- Campos: `id`, `username`, `email`, `password_hash`, `first_name`, `last_name`, `is_active`, `is_admin`, `created_at`, `updated_at`, `last_login`
- Métodos clave: `set_password()`, `check_password()`, `full_name` (property), `to_dict()`, `create_user()` (classmethod)
- Relación: `posts` (one-to-many con cascade delete)

### Post
- Relación inversa con `User` mediante `author` (backref)
- Campo `is_published` para control de visibilidad

---

## 10. Arquitectura de blueprints (app_complex.py)

```
app
├── main_bp       → /           (vistas principales)
├── api_bp        → /api/       (API REST)
├── auth_bp       → /auth/      (login, logout, registro)
└── admin_bp      → /admin/     (panel de administración)
```

---

## 11. Docker — detalles de la imagen

- **Base**: `python:3.11-alpine` (imagen ligera)
- **Seguridad**: usuario no-root (`appuser:appgroup`, UID/GID 1001)
- **Health check**: cada 30s, timeout 30s, 3 reintentos
- **Servidor**: Gunicorn con 2 workers, timeout 120s
- **Puerto expuesto**: 5003 (externo) → 5000 (interno Gunicorn)

> ⚠️ El `HEALTHCHECK` del Dockerfile llama a `localhost:5000/health` (puerto interno), no al 5003.

---

## 12. Estado actual y deuda técnica

| Área | Estado |
|---|---|
| Tests | ❌ Directorio vacío — sin cobertura |
| Migraciones | ⚠️ Directorio presente pero no configurado en `app.py` |
| `app_complex.py` | ⚠️ No es el punto de entrada activo; requiere dependencias adicionales no en `requirements.txt` |
| `SECRET_KEY` por defecto | ⚠️ `'dev-secret-key-v2'` hardcodeado en `app.py` — cambiar en producción |
| Logging | ✅ Configurado en `utils/logging_config.py` (solo activo en versión compleja) |
| CORS | ✅ Habilitado globalmente |

---

## 13. Convenciones del proyecto

- **Idioma del código**: inglés (variables, funciones, comentarios internos)
- **Idioma de mensajes de usuario**: español
- **Respuestas API**: siempre JSON con `timestamp` en ISO 8601
- **Errores**: handlers para 404 y 500 — JSON si la ruta empieza por `/api/`, HTML en caso contrario
- **Seguridad**: nunca exponer `SECRET_KEY` ni credenciales en logs o respuestas API

---

## 14. Próximos pasos sugeridos

1. **Añadir tests** en `/tests/` — usar `pytest` con `TestingConfig`
2. **Activar Flask-Migrate** para gestionar migraciones de DB
3. **Completar `requirements.txt`** con las dependencias de `app_complex.py` si se adopta esa versión
4. **Rotar `SECRET_KEY`** y gestionarla exclusivamente vía variable de entorno
5. **Añadir GitHub Actions** para CI/CD (build, test, push a Docker Hub)
