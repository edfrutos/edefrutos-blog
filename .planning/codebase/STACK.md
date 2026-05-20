# Technology Stack

**Analysis Date:** 2026-05-20

## Languages

**Primary:**
- Python 3.11+ - Backend application (Flask web framework)
- HTML/Jinja2 - Template rendering
- Markdown - Content authoring and storage

**Secondary:**
- CSS - Styling (no framework detected, appears to use custom CSS)
- JavaScript - Frontend interactions (EasyMDE editor for Markdown)

## Runtime

**Environment:**
- Python 3.11 (Alpine Linux 3.11 in Docker)
- System Python 3.14.3 available in development

**Package Manager:**
- pip
- Lockfile: Not present (requirements.txt only)

**Virtual Environment:**
- `.venv/` directory present (standard venv)

## Frameworks

**Core:**
- Flask 2.3.3+ - Web framework
- Werkzeug 2.3.7+ - WSGI utility library
- Gunicorn 21.2.0 - Production WSGI server

**Database:**
- Flask-SQLAlchemy 3.1.1+ - ORM and database abstraction
- Flask-Migrate 4.0.5+ - Database migrations (Alembic wrapper)

**Authentication:**
- Flask-Login 0.6.3+ - Session management
- Flask-Bcrypt 1.0.1+ - Password hashing
- Flask-JWT-Extended 4.6.0+ - JWT token handling for API

**Infrastructure:**
- Flask-CORS 4.0.0+ - Cross-origin resource sharing
- Flask-Mail 0.10.0+ - Email sending integration
- python-dotenv 1.0.0+ - Environment variable loading

**Testing:**
- No test framework explicitly configured in requirements.txt
- `test_functional.py` present but runner not specified

**Build/Dev:**
- Docker with multi-stage Alpine-based build
- No frontend build tools (Webpack, Vite, etc.)

## Key Dependencies

**Critical:**
- Flask 2.3.3+ - Application framework
- Flask-SQLAlchemy 3.1.1+ - Database layer
- Gunicorn 21.2.0 - Production server (binding to 0.0.0.0:5000 with 2 workers)

**Content Processing:**
- Markdown 3.5.1+ - Markdown rendering with extensions (fenced_code, tables, nl2br, attr_list)
- Pillow 10.0.0+ - Image processing for uploads

**Logging:**
- structlog 24.1.0+ - Structured logging
- flask-log-request-id 0.10.1+ - Request ID tracking

**Infrastructure:**
- Flask-CORS 4.0.0+ - API access control
- Flask-JWT-Extended 4.6.0+ - API authentication

## Configuration

**Environment:**
- Configuration via `.env` file (loaded with python-dotenv)
- `.env.example` template provided
- Configuration classes in `config/config.py`: DevelopmentConfig, ProductionConfig, TestingConfig
- Config selection via `FLASK_ENV` environment variable

**Build:**
- `Dockerfile` - Alpine-based production image
- `.dockerignore` - Docker build exclusions
- No docker-compose.yml (single container deployment)

**Key Config Files:**
- `config/config.py` - Flask configuration classes
- `.env` - Environment variables (not committed)
- `.env.example` - Environment variable template

## Platform Requirements

**Development:**
- Python 3.11+
- Virtual environment recommended
- SQLite (default database for development)
- Optional: Docker for containerized development

**Production:**
- Docker container deployment (Alpine Linux base)
- Gunicorn WSGI server with 2 workers
- Health check endpoint at `/health` (30s interval)
- PostgreSQL or SQLite for database
- Port 5003 exposed (configurable via PORT env var)
- Non-root user execution (appuser:appgroup, UID 1001)

**Hosting:**
- Designed for Plesk Obsidian + Ubuntu + MariaDB deployment
- Deployment guide available in `DEPLOY.md`
- Systemd service configuration for Gunicorn
- Nginx reverse proxy support

---

*Stack analysis: 2026-05-20*
