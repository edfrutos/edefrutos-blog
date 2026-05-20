# Codebase Structure

**Analysis Date:** 2026-05-20

## Directory Layout

```
edefrutos-blog/
├── .venv/                  # Python virtual environment (excluded from git)
├── .planning/              # GSD planning artifacts
├── capturas/               # Screenshots and documentation images
├── config/                 # Configuration modules
├── instance/               # Flask instance folder (SQLite db in development)
├── migrations/             # Database migration scripts (Alembic)
├── models/                 # SQLAlchemy ORM models
├── static/                 # Static assets (CSS, JS, uploads)
│   ├── css/                # Custom CSS files (currently empty)
│   ├── js/                 # Custom JavaScript files (currently empty)
│   ├── img/                # Static images (currently empty)
│   └── uploads/            # User-uploaded content
│       └── avatars/        # User avatar images
├── templates/              # Jinja2 HTML templates
│   ├── admin/              # Admin panel templates
│   ├── auth/               # Authentication templates
│   └── email/              # Email notification templates
├── tests/                  # Test modules (currently empty placeholder)
├── utils/                  # Utility modules and helpers
├── views/                  # Flask blueprints (route handlers)
├── app.py                  # Application factory and main entry point
├── app_simple.py           # Simplified app version
├── app_complex.py          # Alternative complex app version
├── create_admin.py         # CLI script to create admin user
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (secrets, not committed)
├── .env.example            # Environment variable template
├── Dockerfile              # Container image definition
├── start.sh                # Container/production startup script
├── run_flask.sh            # Development startup script
└── test_functional.py      # Functional test suite
```

## Directory Purposes

**`config/`:**
- Purpose: Application configuration classes
- Contains: Config classes for development/production/testing
- Key files: `config/config.py`

**`models/`:**
- Purpose: SQLAlchemy ORM database models
- Contains: Entity classes (User, Post)
- Key files: `models/__init__.py` (db initialization), `models/user.py`, `models/post.py`

**`views/`:**
- Purpose: Flask blueprints with route handlers
- Contains: HTTP request handlers organized by feature area
- Key files: `views/main.py` (public routes), `views/auth.py` (authentication), `views/admin.py` (admin panel), `views/api.py` (REST API)

**`templates/`:**
- Purpose: Jinja2 HTML templates
- Contains: Server-side rendered views organized by blueprint
- Key files: `templates/base.html` (layout), `templates/blog.html`, `templates/post_detail.html`, subdirectories for auth/admin/email

**`static/`:**
- Purpose: Static assets served directly by Flask
- Contains: CSS, JavaScript, images, user uploads
- Key files: User-uploaded images with UUID filenames

**`utils/`:**
- Purpose: Shared utility modules
- Contains: Cross-cutting concerns (mail, logging, import/export)
- Key files: `utils/mail.py` (email helpers), `utils/logging_config.py`, `utils/wxr.py` (WordPress XML import)

**`migrations/`:**
- Purpose: Database schema version control
- Contains: Alembic migration scripts
- Generated: Yes (via `flask db migrate`)
- Committed: Yes

**`instance/`:**
- Purpose: Flask instance-specific files (database, uploads)
- Contains: SQLite database file (`app.db` in development)
- Generated: Yes (at runtime)
- Committed: No

**`.venv/`:**
- Purpose: Isolated Python environment
- Contains: Installed packages from `requirements.txt`
- Generated: Yes (via `python -m venv .venv`)
- Committed: No

## Key File Locations

**Entry Points:**
- `app.py`: Main application factory and entry point
- `create_admin.py`: CLI script for admin user creation
- `start.sh`: Production startup script
- `run_flask.sh`: Development startup script

**Configuration:**
- `config/config.py`: Environment-specific config classes
- `.env`: Environment variables (secrets, connection strings)
- `.env.example`: Template showing required env vars

**Core Logic:**
- `views/main.py`: Public blog routes
- `views/auth.py`: User authentication and registration
- `views/admin.py`: Admin dashboard and content management
- `views/api.py`: REST API endpoints
- `models/user.py`: User entity and authentication logic
- `models/post.py`: Blog post entity and publishing logic

**Testing:**
- `test_functional.py`: End-to-end functional tests
- `tests/`: Test module directory (placeholder)

## Naming Conventions

**Files:**
- Python modules: `snake_case.py` (e.g., `auth.py`, `mail.py`, `logging_config.py`)
- Templates: `snake_case.html` (e.g., `post_detail.html`, `forgot_password.html`)
- Shell scripts: `snake_case.sh` (e.g., `run_flask.sh`, `start.sh`)
- Uploaded files: UUID format (e.g., `661a626b1644461bb7cf5155cd2a85ae.png`)

**Directories:**
- All lowercase, singular or plural as appropriate
- No underscores: `templates/`, `models/`, `views/`, `utils/`
- Subdirectories match blueprint names: `templates/admin/`, `templates/auth/`

**Functions:**
- snake_case: `create_app()`, `load_user()`, `inject_pending_users()`
- Route handlers: verb or noun describing action (e.g., `login()`, `register()`, `post_detail()`)

**Variables:**
- snake_case: `login_manager`, `pending_users_count`, `is_approved`
- Avoid abbreviations unless standard (e.g., `bp` for blueprint)

**Classes:**
- PascalCase: `User`, `Post`, `Config`, `DevelopmentConfig`
- Model classes: Singular noun (e.g., `User` not `Users`)

**Blueprint Names:**
- Short, descriptive identifiers: `main_bp`, `auth_bp`, `admin_bp`, `api_bp`
- URL prefixes match blueprint purpose: `/auth`, `/admin`, `/api`

**Database Tables:**
- Plural lowercase: `users`, `posts` (defined in `__tablename__`)
- Foreign keys: `{model}_id` format (e.g., `user_id`)

## Where to Add New Code

**New Feature:**
- Primary code: Determine blueprint area (public → `views/main.py`, admin → `views/admin.py`, API → `views/api.py`)
- If cross-cutting: Create new blueprint in `views/feature.py`, register in `app.py`
- Tests: Add test cases to `test_functional.py` or create new test file in `tests/`

**New Model:**
- Implementation: Create `models/model_name.py`
- Import: Add to `models/__init__.py`
- Migration: Run `flask db migrate -m "Add ModelName"` and `flask db upgrade`

**New Blueprint:**
- Create: `views/blueprint_name.py` with `blueprint_name_bp = Blueprint(...)`
- Register: Add import and `app.register_blueprint(...)` in `app.py:create_app()`
- Templates: Create `templates/blueprint_name/` directory
- URL prefix: Add appropriate prefix when registering (e.g., `/feature`)

**Utilities:**
- Shared helpers: `utils/helper_name.py`
- Email templates: `templates/email/template_name.html`
- Import in route handlers: `from utils.helper_name import function`

**Templates:**
- Page templates: `templates/page_name.html`
- Blueprint-specific: `templates/blueprint_name/page_name.html`
- Email templates: `templates/email/notification_name.html`
- Inherit from: `templates/base.html` for consistent layout

**Static Assets:**
- Custom CSS: `static/css/custom.css`
- Custom JS: `static/js/script.js`
- Images: `static/img/image_name.png`
- User uploads: Handled programmatically, saved to `static/uploads/` with UUID names

**Configuration:**
- Environment variables: Add to `.env` (local) and `.env.example` (template)
- Config classes: Modify `config/config.py` (add to appropriate environment class)
- Secrets: Always use environment variables, never hardcode

## Special Directories

**`migrations/`:**
- Purpose: Database schema version control
- Generated: Yes (via Flask-Migrate commands)
- Committed: Yes (migration scripts must be in version control)
- Management: Use `flask db migrate` to create, `flask db upgrade` to apply

**`instance/`:**
- Purpose: Instance-specific data (SQLite database in development)
- Generated: Yes (Flask creates automatically)
- Committed: No (excluded by `.gitignore`)
- Contents: `app.db` (development database)

**`.venv/`:**
- Purpose: Python virtual environment
- Generated: Yes (manual: `python -m venv .venv`)
- Committed: No (excluded by `.gitignore`)
- Activation: `source .venv/bin/activate` (Unix) or `.venv\Scripts\activate` (Windows)

**`static/uploads/`:**
- Purpose: User-generated content storage
- Generated: Yes (created at runtime if missing)
- Committed: No (files excluded, `.gitkeep` marker committed)
- Contents: Images uploaded via admin editor and user avatars

**`__pycache__/`:**
- Purpose: Python bytecode cache
- Generated: Yes (automatic by Python interpreter)
- Committed: No (excluded by `.gitignore`)
- Management: Can be deleted safely, will regenerate

---

*Structure analysis: 2026-05-20*
