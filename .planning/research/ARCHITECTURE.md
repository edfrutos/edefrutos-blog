# Architecture Research

**Domain:** Flask Blog CMS with Type Hints, Featured Images, and Contact Forms
**Researched:** 2026-05-20
**Confidence:** HIGH

## Standard Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   Presentation Layer (Views)                 │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ main_bp  │  │ auth_bp  │  │ admin_bp │  │contact_bp│    │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘    │
├───────┴─────────────┴─────────────┴─────────────┴───────────┤
│                   Business Logic Layer                       │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐   │
│  │          Models (User, Post) + Type Hints            │   │
│  └──────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                   Utilities Layer                            │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ mail.py     │  │ markdown.py │  │ validators  │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| **Blueprints** | Route handlers with type-annotated views | Flask Blueprint with `@blueprint.route()` decorators |
| **Models** | Database entities with `Mapped` type hints | SQLAlchemy 2.0 declarative models with `mapped_column()` |
| **Utilities** | Shared helpers (email, markdown, validation) | Pure functions with full type annotations |
| **Contact Blueprint** | Contact form handling with validation | New blueprint with manual validation and Flask-Mail integration |
| **Markdown Helpers** | Extract featured images, render content | TreeProcessor extension for image extraction |

## Recommended Project Structure

La estructura existente se mantiene, con extensiones específicas:

```
edefrutos-blog/
├── models/
│   ├── __init__.py        # SQLAlchemy db instance
│   ├── user.py            # User model with Mapped[type] annotations
│   └── post.py            # Post model with Mapped[type] annotations
├── views/
│   ├── main.py            # Blog routes with RouteCallable typing
│   ├── auth.py            # Authentication routes
│   ├── admin.py           # Admin panel routes
│   ├── api.py             # REST API routes
│   └── contact.py         # NEW: Contact form routes with validation
├── utils/
│   ├── mail.py            # Flask-Mail helpers with Gmail App Password
│   ├── markdown.py        # NEW: Featured image extraction + rendering
│   ├── validators.py      # NEW: Manual form validation functions
│   └── logging_config.py  # Existing logging setup
└── app.py                 # Application factory
```

## Architectural Patterns

### Pattern 1: Type-Annotated SQLAlchemy Models

**What:** SQLAlchemy 2.0 con PEP 484 typing usando `Mapped` y `mapped_column()`

**Example:**
```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Post(Base):
    __tablename__ = "posts"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str]
```

### Pattern 2: Featured Image Extraction with TreeProcessor

**What:** Extracción de la primera imagen desde Markdown usando Python-Markdown TreeProcessor

**Example:**
```python
from markdown.treeprocessors import Treeprocessor

class ImgExtractor(Treeprocessor):
    def run(self, doc):
        self.md.images = []
        for image in doc.findall('.//img'):
            src = image.get('src')
            if src:
                self.md.images.append(src)
```

### Pattern 3: Flask-Mail with Gmail App Password

**Example:**
```python
class Config:
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')  # Gmail App Password
```

## Sources

- SQLAlchemy 2.0 Migration Guide — HIGH confidence
- Flask Typing Module — HIGH confidence
- Python-Markdown TreeProcessor — HIGH confidence

---
*Architecture research for: Flask Blog CMS*
*Researched: 2026-05-20*
