# Phase 1: Type Hints Foundation - Context

**Gathered:** 2026-05-20
**Status:** Ready for planning

<domain>
## Phase Boundary

Este phase establece type-safe codebase con SQLAlchemy 2.0 annotations que previene errores de tipo en runtime. Cubre models (User, Post), utilities (mail, wxr, logging), y views (main, auth, admin, api) con type hints completos, configuración de Pyright strict, y CI enforcement.

**No incluye:** Testing completo (Phase futuro), migraciones con Flask-Migrate (diferido), structured logging (diferido).

</domain>

<decisions>
## Implementation Decisions

### Type Checker & Configuration
- **D-01:** Usar **Pyright** (no mypy) — 97.8% conformance vs 58.3%, Flask migró oficialmente a Pyright
- **D-02:** Configuración **--strict** con **--warn-return-any** desde día 1 — máximo enforcement, previene type pollution con `Any`
- **D-03:** **CI bloqueante** — type checking bloquea merges con warnings, garantiza zero warnings en main
- **D-04:** **type: ignore** solo con documentación — comentario explicando por qué es necesario + issue tracking cuando sea inevitable (ej: db.relationship() bugs)

### Orden de Implementación
- **D-05:** Secuencia **Models → Utils → Views** — models son fundación, si models están tipados todo lo que los usa se beneficia
- **D-06:** **Ambos models juntos** (User + Post) en un PR — solo 2 modelos, manejable
- **D-07:** **Todos los utils juntos** (mail.py, wxr.py, logging_config.py) en un PR — archivos pequeños, natural agrupar
- **D-08:** Views **simples primero** (main.py + api.py), luego **complejos** (auth.py + admin.py) — reduce riesgo, valida patterns en código simple antes de aplicar a código complejo

### Manejo de Tipos Ambiguos
- **D-09:** **Early return pattern** para Optional — `if value is None: return early`, explícito y type-safe
- **D-10:** **Union explícito** para funciones con tipos mixtos — `Union[A, B]` explícito, type checker entiende ambos casos
- **D-11:** **Crear helpers** para patterns comunes — funciones como `unwrap()`, `get_or_default()` reducen boilerplate
- **D-12:** **Wrappers tipados** para Flask helpers — `typed_flash(msg: str)`, `typed_redirect(url: str)` en lugar de usar as-is

### Claude's Discretion
- Cómo manejar gaps de librerías (db.relationship() bugs, etc.) — Claude decide si usar type: ignore documentado o workarounds según el caso

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Research Documents
- `.planning/research/STACK.md` — Pyright vs mypy comparison, Flask 3.1.3 type annotations, SQLAlchemy 2.0 `Mapped[]` patterns
- `.planning/research/PITFALLS.md` — Type pollution con `Any`, Optional sin None checks, SQLAlchemy relationship typing bugs

### Project Context
- `.planning/PROJECT.md` — Core value: código confiable, decisiones clave sobre type safety
- `.planning/REQUIREMENTS.md` — TYPE-01 through TYPE-05 con acceptance criteria
- `.planning/ROADMAP.md` — Phase 1 goal y success criteria

### Codebase Maps
- `.planning/codebase/CONVENTIONS.md` — Naming patterns actuales, import organization, error handling patterns
- `.planning/codebase/STRUCTURE.md` — Directory layout: models/, views/, utils/, integration points
- `.planning/codebase/STACK.md` — Flask 3.1.3, SQLAlchemy, Python 3.11

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- **models/**: `models/user.py` (User), `models/post.py` (Post) — 2 SQLAlchemy models para tipar con `Mapped[type]`
- **views/**: `main.py` (public), `auth.py` (authentication), `admin.py` (admin panel), `api.py` (REST) — 4 blueprints, simples primero (main, api)
- **utils/**: `mail.py` (email), `wxr.py` (WordPress export), `logging_config.py` — 3 utilities para tipar
- **config/config.py**: Config classes ya estructuradas

### Established Patterns
- **Naming**: Snake case para funciones/variables, PascalCase para clases, `_` prefix para private
- **Import order**: stdlib → third-party → local (mantener al agregar `from typing import`)
- **Error handling**: Try-except con flash messages, abort() para HTTP errors
- **No type hints existentes**: Codebase completamente sin tipos, tabla rasa

### Integration Points
- **models/__init__.py**: db initialization, agregar SQLAlchemy 2.0 imports aquí
- **Blueprints**: Ya registrados en views/, agregar ResponseReturnValue types
- **config/config.py**: Config classes, tipar config properties
- **No CI setup**: Agregar GitHub Actions workflow o similar para Pyright

</code_context>

<specifics>
## Specific Ideas

**SQLAlchemy 2.0 Mapped Pattern** (de research):
```python
from sqlalchemy.orm import Mapped, mapped_column

class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str]
```

**Flask ResponseReturnValue** (de research):
```python
from flask.typing import ResponseReturnValue

def index() -> ResponseReturnValue:
    return render_template('index.html')
```

**Early Return Pattern** (decisión D-09):
```python
def process_user(user_id: str | None) -> User:
    if user_id is None:
        raise ValueError("user_id required")
    return User.query.get(user_id)
```

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope. User focused on type hints implementation, no scope creep.

</deferred>

---

*Phase: 01-type-hints-foundation*
*Context gathered: 2026-05-20*
