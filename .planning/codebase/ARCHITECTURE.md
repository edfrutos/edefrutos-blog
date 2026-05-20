# Architecture

**Analysis Date:** 2026-05-20

## Pattern Overview

**Overall:** Flask Blueprint MVC Architecture with Factory Pattern

**Key Characteristics:**
- Application factory pattern for flexible configuration
- Blueprint-based modular organization (main, auth, admin, api)
- SQLAlchemy ORM for data persistence
- Server-side rendered templates with Jinja2
- RESTful API endpoints alongside web views

## Layers

**Presentation Layer (Views/Blueprints):**
- Purpose: Handle HTTP requests, route to business logic, render responses
- Location: `views/`
- Contains: Flask Blueprints with route handlers
- Depends on: Models, utilities, templates
- Used by: External HTTP clients, browsers

**Business Logic Layer (Models):**
- Purpose: Domain entities, data validation, business rules
- Location: `models/`
- Contains: SQLAlchemy ORM models (User, Post)
- Depends on: Database (SQLAlchemy db instance)
- Used by: View blueprints, API handlers

**Data Access Layer (Database):**
- Purpose: Persist and retrieve data
- Location: SQLAlchemy abstraction via `models/__init__.py`
- Contains: Database connection, migrations
- Depends on: SQLite (development) or PostgreSQL (production)
- Used by: Models layer

**Utilities Layer (Cross-cutting Concerns):**
- Purpose: Shared services (email, logging, import/export)
- Location: `utils/`
- Contains: Mail helpers, logging config, WXR parser
- Depends on: Configuration
- Used by: View blueprints

**Configuration Layer:**
- Purpose: Environment-specific settings
- Location: `config/config.py`
- Contains: Config classes (Development, Production, Testing)
- Depends on: Environment variables
- Used by: Application factory

## Data Flow

**Public Post View Flow:**

1. User requests `/blog` → `views/main.py:blog()`
2. Blueprint queries `Post.query.filter_by(is_published=True)`
3. SQLAlchemy executes database query
4. Posts paginated and passed to template
5. `templates/blog.html` renders with Jinja2
6. Markdown content rendered via custom filter
7. HTML response returned to client

**State Management:**
- Session: Flask-Login manages user sessions via secure cookies
- Database: SQLAlchemy session with automatic transaction management
- Forms: POST data processed directly from `request.form`

**Authentication Flow:**

1. User submits login form → `views/auth.py:login()`
2. Query User by username or email
3. Validate password with bcrypt hash
4. Check approval status (`is_approved`, `is_active`)
5. `login_user()` creates secure session cookie
6. Update `last_login` timestamp
7. Redirect to dashboard or requested page

## Key Abstractions

**Blueprint:**
- Purpose: Modular route organization
- Examples: `views/main.py` (main_bp), `views/auth.py` (auth_bp), `views/admin.py` (admin_bp), `views/api.py` (api_bp)
- Pattern: Each blueprint groups related routes under a URL prefix

**Model:**
- Purpose: Database entity with business logic
- Examples: `models/user.py` (User), `models/post.py` (Post)
- Pattern: SQLAlchemy declarative models inheriting from `db.Model`

**Application Factory:**
- Purpose: Create Flask app instances with different configurations
- Examples: `app.py:create_app(config_name)`
- Pattern: Function returns configured app instance

**Decorator-based Authorization:**
- Purpose: Protect routes with access control
- Examples: `@login_required`, `@admin_required` in `views/admin.py`
- Pattern: Wrapped decorators check user state and abort with 403 if unauthorized

## Entry Points

**Main Application Entry:**
- Location: `app.py`
- Triggers: Direct execution (`python app.py`) or WSGI server (gunicorn)
- Responsibilities: Create Flask app, register blueprints, initialize database, seed admin user, run development server

**CLI Scripts:**
- Location: `create_admin.py`
- Triggers: Manual execution for admin user creation
- Responsibilities: Create admin user with command-line inputs

**Shell Scripts:**
- Location: `start.sh`, `run_flask.sh`
- Triggers: Manual execution or container startup
- Responsibilities: Set environment, activate venv, run Flask app

## Error Handling

**Strategy:** Centralized error handlers with dual response format (HTML/JSON)

**Patterns:**
- Route-level validation with flash messages and redirects
- Model-level validation in model methods (e.g., `User.create_user()`)
- Database rollback in 500 handler: `db.session.rollback()`
- Content-type aware responses: JSON for `/api/*`, HTML templates for web routes
- 404/403/500 handlers registered at app level in `app.py`

**Error Flow:**
1. Exception raised in route handler
2. Flask catches exception
3. Appropriate error handler invoked based on status code
4. Check `request.path.startswith('/api/')` to determine response format
5. Return JSON error object or render error template

## Cross-Cutting Concerns

**Logging:** Structured logging via `utils/logging_config.py` with request ID tracking

**Validation:** 
- Form validation inline in route handlers
- Model-level validation in create/update methods
- Password strength enforced in `views/auth.py:register()`

**Authentication:** 
- Flask-Login with session management
- Password hashing via Flask-Bcrypt
- Token-based password reset with expiration
- User approval workflow (is_approved flag)

**Authorization:**
- Role-based: `is_admin` flag on User model
- Decorator pattern: `@admin_required` in `views/admin.py`
- Template context: `inject_pending_users()` shows admin-only data

**Email Notifications:**
- Flask-Mail integration via `utils/mail.py`
- Templates in `templates/email/`
- Use cases: user approval, password reset

**Content Rendering:**
- Markdown to HTML via custom Jinja2 filter
- Extensions: fenced_code, tables, nl2br, attr_list
- Sanitization: MarkupSafe wraps rendered HTML

**File Uploads:**
- Image uploads to `static/uploads/` and `static/uploads/avatars/`
- UUID-based filenames to avoid collisions
- Pillow for image processing
- File size limits in config

**Database Migrations:**
- Flask-Migrate (Alembic) integration
- Migrations directory: `migrations/`
- Commands: `flask db migrate`, `flask db upgrade`

---

*Architecture analysis: 2026-05-20*
