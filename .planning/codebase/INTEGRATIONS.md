# External Integrations

**Analysis Date:** 2026-05-20

## APIs & External Services

**Email Service:**
- Gmail SMTP - Email delivery for notifications and password recovery
  - SDK/Client: Flask-Mail 0.10.0+
  - Auth: `MAIL_USERNAME` and `MAIL_PASSWORD` (App Password)
  - Server: smtp.gmail.com:587 (TLS enabled)
  - Configuration: `config/config.py` and `.env`
  - Implementation: `utils/mail.py`

**Content Delivery:**
- No CDN integration detected
- Static files served directly by Flask/Gunicorn

**Third-Party Editors:**
- EasyMDE - Client-side Markdown editor (referenced in documentation)
  - No server-side integration
  - Loaded from templates for blog post editing

## Data Storage

**Databases:**
- SQLite (default development)
  - Connection: `DATABASE_URL=sqlite:///app.db`
  - Client: Flask-SQLAlchemy 3.1.1+
  - Location: `app.db` in project root
  
- PostgreSQL (production ready)
  - Connection: `DATABASE_URL=postgresql://user:password@host:port/dbname`
  - Client: Flask-SQLAlchemy 3.1.1+
  - URL rewriting: postgres:// → postgresql:// for SQLAlchemy compatibility
  - Deployed configuration: MariaDB/MySQL on Plesk Obsidian

**File Storage:**
- Local filesystem only
  - Uploads: `static/uploads/` directory
  - Avatars: `static/uploads/avatars/` subdirectory
  - Max file size: 16MB (configured via `MAX_CONTENT_LENGTH`)
  - Max image size: 5MB per image
  - Allowed extensions: jpg, jpeg, png, gif, webp
  - No cloud storage integration (S3, Azure Blob, Cloudinary, etc.)

**Caching:**
- None detected
- No Redis, Memcached, or Flask-Caching integration

## Authentication & Identity

**Auth Provider:**
- Custom (Flask-Login + Flask-Bcrypt)
  - Implementation: `models/user.py`, `views/auth.py`
  - Session-based authentication with Flask-Login
  - Password hashing with Bcrypt
  - JWT tokens for API endpoints (Flask-JWT-Extended)
  - User approval workflow (admin must approve new registrations)

**Token Management:**
- Password reset tokens stored in database (`users.reset_token`)
- JWT tokens for API access (1 hour expiration)
- No OAuth, SAML, or social login integration

**Session Storage:**
- Flask sessions (cookie-based, server-side secret key)
- No external session store (Redis, Memcached)

## Monitoring & Observability

**Error Tracking:**
- None detected
- No Sentry, Rollbar, or similar integration

**Logs:**
- Structured logging with structlog 24.1.0+
- Request ID tracking with flask-log-request-id 0.10.1+
- Configuration: `utils/logging_config.py`
- Output: Standard output (stdout/stderr)
- No external log aggregation (Papertrail, Loggly, CloudWatch)

**Application Monitoring:**
- Custom health check endpoint: `/health`
  - Database connectivity check
  - Returns 200 (healthy) or 503 (unhealthy)
  - Used by Docker HEALTHCHECK (30s interval)
- Metrics endpoint: `/metrics`
  - Application name and version
  - Python version and platform
  - No Prometheus, Datadog, or New Relic integration

## CI/CD & Deployment

**Hosting:**
- Manual deployment to Plesk Obsidian
  - Gunicorn as systemd service
  - Nginx reverse proxy
  - SSL via Let's Encrypt
  - Deployment guide: `DEPLOY.md`

**CI Pipeline:**
- None detected
- No GitHub Actions, GitLab CI, CircleCI, or Jenkins configuration

**Container Registry:**
- Local Docker builds only
- No Docker Hub, ECR, or GCR integration

**Database Migrations:**
- Flask-Migrate (Alembic wrapper)
- Manual execution: `flask db migrate` and `flask db upgrade`
- Migration directory: `migrations/` (exists but empty)

## Environment Configuration

**Required env vars:**
- `SECRET_KEY` - Flask session secret
- `JWT_SECRET_KEY` - JWT token signing key
- `DATABASE_URL` - Database connection string
- `MAIL_USERNAME` - Gmail account for sending emails
- `MAIL_PASSWORD` - Gmail App Password (16 characters)
- `MAIL_DEFAULT_SENDER` - Email sender address

**Optional env vars:**
- `FLASK_ENV` - Environment name (development/production/testing)
- `FLASK_DEBUG` - Debug mode toggle
- `HOST` - Server bind host (default: 0.0.0.0)
- `PORT` - Server port (default: 5003)
- `MAIL_SERVER` - SMTP server (default: smtp.gmail.com)
- `MAIL_PORT` - SMTP port (default: 587)
- `MAIL_USE_TLS` - Enable TLS (default: true)

**Secrets location:**
- `.env` file in project root (not committed, 600 permissions recommended)
- `.env.example` template provided for reference

## Webhooks & Callbacks

**Incoming:**
- None detected
- No webhook endpoints for external service integrations

**Outgoing:**
- None detected
- No webhook notifications to external services
- Email notifications only (via SMTP)

## Export/Import Integrations

**WordPress Export:**
- WXR (WordPress eXtended RSS) format export
  - Implementation: `utils/wxr.py`
  - Endpoint: `/admin/export` (admin only)
  - Exports all posts with metadata for WordPress import
  - No direct WordPress API integration

**Import:**
- No import functionality detected
- No RSS feed parsing or external content import

## Content Management

**Markdown Processing:**
- Python-Markdown 3.5.1+ library (not an external service)
  - Extensions: fenced_code, tables, nl2br, attr_list
  - Custom Jinja2 filter: `markdown` in `app.py`
  - Server-side rendering only

**Image Processing:**
- Pillow 10.0.0+ (local library, not an external service)
  - Upload handling in admin views
  - No image optimization service (Cloudinary, Imgix, etc.)

---

*Integration audit: 2026-05-20*
