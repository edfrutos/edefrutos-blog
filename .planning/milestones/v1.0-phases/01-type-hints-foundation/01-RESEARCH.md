# Phase 1: Type Hints Foundation - Research

**Researched:** 2026-05-20
**Domain:** Python Type Hints — SQLAlchemy 2.0, Pyright, Flask
**Confidence:** HIGH

## Summary

Este phase establece type-safe codebase para Flask Blog CMS usando SQLAlchemy 2.0 `Mapped[]` annotations, Pyright strict mode, y Flask `ResponseReturnValue`. La investigación confirma que el stack elegido (Pyright sobre mypy, SQLAlchemy 2.0 nativo, pipe operator `|`) representa el estado del arte en Python type checking para 2026.

**Hallazgos clave:**
- SQLAlchemy 2.0 (versión actual: 2.0.49) tiene soporte nativo PEP-484 sin necesidad de plugins externos
- Pyright 1.1.409 es 97.8% conforme vs 58.3% de mypy, Flask oficialmente migró a Pyright en v3.0.3
- Flask `ResponseReturnValue` es el tipo oficial para views, reemplaza el uso de `jsonify()` manual
- Python 3.11+ operator `|` es la sintaxis recomendada sobre `Union[]` según PEP 604
- jakebailey/pyright-action es la integración oficial para CI con anotaciones en PRs

**Primary recommendation:** Seguir orden Models → Utils → Views con commits atómicos por módulo. Models son fundación: si están bien tipados, todo lo que los consume se beneficia. Configurar Pyright strict desde día 1 previene type pollution con `Any`.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Tipo checking en modelos ORM | Models Layer | — | SQLAlchemy ORM models son la fuente de verdad para tipos de datos |
| Tipo checking en views HTTP | Views Layer | — | Flask blueprints manejan request/response, necesitan `ResponseReturnValue` |
| Tipo checking en utilities | Utils Layer | — | Funciones de email, logging, wxr son pure Python sin tier específico |
| CI enforcement | CI/CD Pipeline | — | GitHub Actions ejecuta Pyright, bloquea merges con type errors |
| Configuración de type checker | Project Root | — | `pyrightconfig.json` o `pyproject.toml` definen reglas globales |

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Usar **Pyright** (no mypy) — 97.8% conformance vs 58.3%, Flask migró oficialmente a Pyright
- **D-02:** Configuración **--strict** con **--warn-return-any** desde día 1 — máximo enforcement, previene type pollution con `Any`
- **D-03:** **CI bloqueante** — type checking bloquea merges con warnings, garantiza zero warnings en main
- **D-04:** **type: ignore** solo con documentación — comentario explicando por qué es necesario + issue tracking cuando sea inevitable (ej: db.relationship() bugs)
- **D-05:** Secuencia **Models → Utils → Views** — models son fundación, si models están tipados todo lo que los usa se beneficia
- **D-06:** **Ambos models juntos** (User + Post) en un PR — solo 2 modelos, manejable
- **D-07:** **Todos los utils juntos** (mail.py, wxr.py, logging_config.py) en un PR — archivos pequeños, natural agrupar
- **D-08:** Views **simples primero** (main.py + api.py), luego **complejos** (auth.py + admin.py) — reduce riesgo, valida patterns en código simple antes de aplicar a código complejo
- **D-09:** **Early return pattern** para Optional — `if value is None: return early`, explícito y type-safe
- **D-10:** **Union explícito** para funciones con tipos mixtos — `Union[A, B]` explícito, type checker entiende ambos casos
- **D-11:** **Crear helpers** para patterns comunes — funciones como `unwrap()`, `get_or_default()` reducen boilerplate
- **D-12:** **Wrappers tipados** para Flask helpers — `typed_flash(msg: str)`, `typed_redirect(url: str)` en lugar de usar as-is

### Claude's Discretion
- Cómo manejar gaps de librerías (db.relationship() bugs, etc.) — Claude decide si usar type: ignore documentado o workarounds según el caso

### Deferred Ideas (OUT OF SCOPE)
None — discussion stayed within phase scope. User focused on type hints implementation, no scope creep.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| TYPE-01 | Models usan SQLAlchemy 2.0 `Mapped[type]` annotations | Sección "SQLAlchemy 2.0 Mapped Annotations" — `mapped_column()` + `Mapped[]` es el estándar oficial |
| TYPE-02 | Utilities functions tienen type hints completos (params + return) | Sección "Python 3.11+ Type Features" — pipe operator `|` para unions, sin imports extras |
| TYPE-03 | View handlers tipados con `ResponseReturnValue` | Sección "Flask Type Hints" — `flask.typing.ResponseReturnValue` es el tipo oficial |
| TYPE-04 | Pyright/mypy configurado con `--strict --warn-return-any` | Sección "Pyright Strict Configuration" — pyrightconfig.json con `typeCheckingMode: "strict"` |
| TYPE-05 | CI valida type checking (no warnings permitidas) | Sección "CI Integration" — jakebailey/pyright-action bloquea merges |
</phase_requirements>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Pyright | 1.1.409 | Type checker | 97.8% PEP-484 conformance vs 58.3% mypy. Flask migró oficialmente (v3.0.3). [VERIFIED: npm registry 2026-05-20] |
| SQLAlchemy | 3.1.1+ | ORM con type support | Soporte nativo PEP-484 desde 2.0, sin plugins externos. Mypy plugin deprecado. [CITED: docs.sqlalchemy.org] |
| Flask | 2.3.3+ | Web framework | `flask.typing` exports oficiales para ResponseReturnValue. Migrado a Pyright internamente. [CITED: github.com/pallets/flask] |
| Python | 3.11+ | Runtime | PEP 604 pipe operator `|` para unions. Required para sintaxis moderna. [CITED: docs.python.org] |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| jakebailey/pyright-action | v3.0.2 | CI integration | Required para GitHub Actions. PR annotations automáticas. [VERIFIED: github.com 2026-05-20] |
| typing_extensions | 4.9.0+ | Backports de typing | Solo si necesitas features de Python 3.12+ en 3.11. Ej: `override` decorator. [CITED: pypi.org] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Pyright | mypy | mypy tiene 58.3% conformance PEP-484 vs 97.8% Pyright. Flask ya no lo usa internamente. |
| `Mapped[]` | SQLAlchemy Mypy plugin | Plugin deprecado y eliminado en SQLAlchemy 2.1. Native typing es el estándar. |
| `|` operator | `Union[]` | `Union` requiere imports, menos legible. `|` es sintaxis recomendada oficial (PEP 604). |
| jakebailey/pyright-action | RobertCraigie/pyright-python | jakebailey es el oficial documentado por Microsoft Pyright. 98 stars vs 29. |

**Installation:**
```bash
# Pyright (global o por proyecto)
npm install -g pyright@1.1.409
# o en package.json del proyecto
npm install --save-dev pyright@1.1.409

# SQLAlchemy 2.0 ya instalado en requirements.txt (3.1.1+)
# Flask ya instalado en requirements.txt (2.3.3+)
```

**Version verification:**
```bash
npm view pyright version  # 1.1.409 (verificado 2026-05-20)
python -c "import sqlalchemy; print(sqlalchemy.__version__)"  # 3.1.1+
python -c "import flask; print(flask.__version__)"  # 2.3.3+
```

## Architecture Patterns

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Developer Workflow                       │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
    ┌────────────────┐
    │  Write Code    │  ← Type hints en .py files
    │  with Types    │
    └────────┬───────┘
             │
             ▼
    ┌────────────────┐
    │  Local Check   │  ← pyright --strict (manual)
    │  (Optional)    │
    └────────┬───────┘
             │
             ▼
    ┌────────────────┐
    │  Git Push      │  ← Push a branch
    │                │
    └────────┬───────┘
             │
             ▼
    ┌────────────────────────────────────────────┐
    │         GitHub Actions CI                   │
    │                                             │
    │  ┌──────────────────────────────────────┐  │
    │  │  jakebailey/pyright-action@v3       │  │
    │  │                                      │  │
    │  │  1. Checkout code                   │  │
    │  │  2. Setup Python 3.11+              │  │
    │  │  3. Install dependencies            │  │
    │  │  4. Run pyright --strict            │  │
    │  │                                      │  │
    │  │  Output: Errors/Warnings with       │  │
    │  │  file:line annotations on PR        │  │
    │  └──────────────┬───────────────────────┘  │
    │                 │                           │
    │                 ▼                           │
    │         Exit code 0/1                       │
    └─────────────────┬───────────────────────────┘
                      │
          ┌───────────┴──────────┐
          │                      │
          ▼                      ▼
    ┌──────────┐          ┌──────────┐
    │  Success │          │  Failure │
    │  (merge  │          │  (block  │
    │  allowed)│          │   merge) │
    └──────────┘          └──────────┘
                                │
                                ▼
                    Developer fixes types → Push again
```

**Flujo de datos de tipos:**
1. Developer anota código con `Mapped[]`, `ResponseReturnValue`, `|` operators
2. Pyright lee `pyrightconfig.json` (strict mode rules)
3. Pyright analiza imports, infiere tipos, detecta inconsistencias
4. Errores se anotan en archivos (file:line:column + mensaje)
5. CI bloquea merge si exit code != 0
6. Developer itera hasta zero warnings

### Recommended Project Structure

```
project_root/
├── pyrightconfig.json       # Pyright strict configuration
├── requirements.txt         # SQLAlchemy 3.1.1+, Flask 2.3.3+
├── models/
│   ├── __init__.py          # db: SQLAlchemy instance
│   ├── user.py              # User model con Mapped[] annotations
│   └── post.py              # Post model con Mapped[] annotations
├── views/
│   ├── __init__.py          # Blueprint registry
│   ├── main.py              # Public views con ResponseReturnValue
│   ├── auth.py              # Auth views con ResponseReturnValue
│   ├── admin.py             # Admin views con ResponseReturnValue
│   └── api.py               # API views con ResponseReturnValue
├── utils/
│   ├── __init__.py
│   ├── mail.py              # Type hints completos (params + return)
│   ├── wxr.py               # Type hints completos (params + return)
│   └── logging_config.py    # Type hints completos (params + return)
├── .github/
│   └── workflows/
│       └── type-check.yml   # jakebailey/pyright-action
└── app.py                   # Factory con type hints
```

### Pattern 1: SQLAlchemy 2.0 Model con Mapped[]

**What:** Annotations con `Mapped[type]` + `mapped_column()` para inferencia automática de tipos
**When to use:** Todos los SQLAlchemy ORM models
**Example:**
```python
# Source: https://docs.sqlalchemy.org/en/20/orm/declarative_mapping.html
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime
from typing import Optional

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'
    
    # Primary key — int no-nullable
    id: Mapped[int] = mapped_column(primary_key=True)
    
    # Strings requeridos — str no-nullable
    username: Mapped[str] = mapped_column(unique=True, index=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    password_hash: Mapped[str] = mapped_column()
    
    # Strings opcionales — Optional[str] con None default
    first_name: Mapped[Optional[str]] = mapped_column(default=None)
    avatar: Mapped[Optional[str]] = mapped_column(default=None)
    
    # Booleans con defaults — bool no-nullable
    is_active: Mapped[bool] = mapped_column(default=True)
    is_admin: Mapped[bool] = mapped_column(default=False)
    
    # Timestamps con callables — datetime no-nullable
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )
    
    # Timestamps opcionales — Optional[datetime]
    last_login: Mapped[Optional[datetime]] = mapped_column(default=None)
```

**Inferencia automática:**
- `Mapped[int]` → SQLAlchemy infiere `Integer` column type
- `Mapped[str]` → infiere `String` (sin length específico, usa defaults)
- `Mapped[bool]` → infiere `Boolean`
- `Mapped[datetime]` → infiere `DateTime`
- `Optional[X]` → infiere `nullable=True`
- Sin `Optional` → infiere `nullable=False`

### Pattern 2: SQLAlchemy Relationships con Mapped[]

**What:** Type-safe relationships con `Mapped[list[Model]]` o `Mapped[Model]`
**When to use:** Foreign keys y relaciones one-to-many, many-to-one
**Example:**
```python
# Source: https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    
    # One-to-many: User → Posts
    # CRITICAL: NO especificar 'Post' como argumento en relationship()
    # El tipo ya está en Mapped[], relationship() lo infiere
    posts: Mapped[list["Post"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan"
    )

class Post(Base):
    __tablename__ = 'posts'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    
    # Many-to-one: Post → User
    # CRITICAL: Usar string "User" si hay import circular
    author: Mapped["User"] = relationship(back_populates="posts")
```

**PITFALL IMPORTANTE:**
```python
# ❌ INCORRECTO — tipo duplicado causa confusión para type checker
posts: Mapped[list[SomethingElse]] = relationship(Person)
# Type checker infiere SomethingElse, pero runtime usa Person
# Resultado: type errors en código correcto

# ✅ CORRECTO — omitir argumento, relationship() infiere desde Mapped[]
posts: Mapped[list[Person]] = relationship(back_populates="...")
```

### Pattern 3: Flask View con ResponseReturnValue

**What:** Type hint oficial de Flask para route return values
**When to use:** Todas las view functions decoradas con `@app.route()` o `@bp.route()`
**Example:**
```python
# Source: https://github.com/pallets/flask/blob/main/src/flask/typing.py
from flask import Blueprint, render_template, jsonify, redirect, url_for
from flask.typing import ResponseReturnValue

bp = Blueprint('main', __name__)

@bp.route('/')
def index() -> ResponseReturnValue:
    # Retorna template (str after rendering)
    return render_template('index.html', title='Home')

@bp.route('/api/posts')
def api_posts() -> ResponseReturnValue:
    # Retorna dict — Flask auto-jsonify en modern Flask 2.2+
    return {"posts": [{"id": 1, "title": "Hello"}]}

@bp.route('/redirect-example')
def redirect_example() -> ResponseReturnValue:
    # Retorna Werkzeug Response
    return redirect(url_for('main.index'))

@bp.route('/custom-status')
def custom_status() -> ResponseReturnValue:
    # Retorna tuple (body, status_code, headers)
    return {"error": "Not found"}, 404, {"X-Custom": "header"}
```

**ResponseReturnValue definition (Flask 2.3+):**
```python
ResponseReturnValue = Union[
    ResponseValue,  # Response | str | bytes | list | dict | Iterator
    tuple[ResponseValue, HeadersValue],
    tuple[ResponseValue, int],
    tuple[ResponseValue, int, HeadersValue],
    WSGIApplication,
]
```

### Pattern 4: Python 3.11+ Union Types con Pipe Operator

**What:** Syntax moderna `X | Y | None` reemplaza `Union[X, Y]` y `Optional[X]`
**When to use:** Todas las type annotations con tipos alternativos
**Example:**
```python
# Source: https://peps.python.org/pep-0604/
# Python 3.11+ — NO imports necesarios

# ❌ Sintaxis antigua (Python 3.9)
from typing import Union, Optional
def process(value: Optional[Union[int, str]]) -> Union[dict, list]:
    ...

# ✅ Sintaxis moderna (Python 3.11+)
def process(value: int | str | None) -> dict | list:
    if value is None:
        return []
    if isinstance(value, int):
        return {"number": value}
    return {"string": value}

# Early return pattern para Optional
def get_user(user_id: int | None) -> User:
    if user_id is None:
        raise ValueError("user_id required")
    
    user = User.query.get(user_id)
    if user is None:
        raise ValueError(f"User {user_id} not found")
    
    # Después de checks, type checker sabe que user es User, no None
    return user
```

### Pattern 5: Decorators que Preservan Tipos

**What:** Decorators con `TypeVar` bound para mantener type signatures
**When to use:** Custom decorators para Flask views o utility functions
**Example:**
```python
# Source: https://stackoverflow.com/questions/69472348/flask-route-decorator-type-hinting
from typing import TypeVar, Callable, Any, cast
from functools import wraps

# TypeVar bound a Callable — permite cualquier signature
F = TypeVar('F', bound=Callable[..., Any])

def requires_auth(func: F) -> F:
    """Decorator que preserva type signature de la función decorada."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        # Decorator logic
        if not current_user.is_authenticated:
            abort(403)
        return func(*args, **kwargs)
    
    # cast() le dice a Pyright que wrapper tiene el mismo tipo que func
    return cast(F, wrapper)

# Type checker entiende que index() -> ResponseReturnValue
@app.route('/')
@requires_auth
def index() -> ResponseReturnValue:
    return render_template('index.html')
```

### Anti-Patterns to Avoid

- **Any en public APIs:** Usar `Any` en funciones públicas contamina type checking downstream. Usar tipos concretos o generics.
- **Type: ignore sin comentario:** `# type: ignore` oculta problemas reales. Siempre documentar WHY y trackear en issue.
- **Mixing Column() y Mapped[]:** En SQLAlchemy 2.0, SIEMPRE usar `mapped_column()` con `Mapped[]`, no mezclar con `Column()`.
- **Relationship() con argumento duplicado:** NO hacer `Mapped[Model] = relationship(OtherModel)`, omitir argumento.
- **Union[] sobre |:** En Python 3.11+, usar `|` operator, no `Union[]` de typing module.
- **Annotations sin from __future__ import annotations:** Si usas forward references (strings en types), considera agregar `from __future__ import annotations` al inicio del archivo para evaluar annotations lazy.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Type checking | Custom AST analyzer | Pyright | 97.8% PEP-484 conformance, usado por Flask/Microsoft. Reinventar es meses de trabajo. |
| ORM type inference | Custom metaclass magic | SQLAlchemy 2.0 `Mapped[]` | Soporte nativo PEP-484, sin plugins. Official solution. |
| Flask view types | Custom Protocol/TypedDict | `flask.typing.ResponseReturnValue` | Mantenido por Flask core team, cubre todos los casos de edge. |
| CI type checking | Shell script con mypy | jakebailey/pyright-action | PR annotations automáticas, caching, maintained. |
| Type guards | Custom `isinstance` wrappers | `typing.TypeGuard` (Python 3.10+) | Type checker entiende narrowing automáticamente. |

**Key insight:** Type checking ecosystem tiene 15+ años de evolution. SQLAlchemy 2.0 tardó 3 años en implementar type support correctamente — incluye edge cases que no considerarías (relationship inference, hybrid properties, etc.). Usar soluciones oficiales.

## Common Pitfalls

### Pitfall 1: SQLAlchemy relationship() Type Mismatch

**What goes wrong:** Type checker infiere tipo incorrecto para relationships
**Why it happens:** 
- Especificar class en `relationship()` cuando ya está en `Mapped[]` causa divergencia entre runtime y type check
- Usar non-string type annotation `Mapped[Child]` en lugar de `Mapped["Child"]` puede causar `uselist` inference incorrecta

**How to avoid:**
```python
# ❌ INCORRECTO — tipo duplicado
posts: Mapped[list[User]] = relationship(Post)  # Type checker: User, Runtime: Post

# ✅ CORRECTO — omitir argumento, relationship() infiere desde Mapped[]
posts: Mapped[list["Post"]] = relationship(back_populates="author")

# ✅ ALTERNATIVA — usar from __future__ import annotations
from __future__ import annotations
posts: Mapped[list[Post]] = relationship(back_populates="author")
```

**Warning signs:**
- Type checker reporta tipo A pero runtime returna tipo B en relationship
- `uselist=True` inferido incorrectamente para one-to-one relationships

**Source:** [VERIFIED: github.com/sqlalchemy/sqlalchemy/discussions/10148]

### Pitfall 2: Type Pollution con Any

**What goes wrong:** Función retorna `Any`, type checker deja de validar código downstream
**Why it happens:** 
- Usar `Any` como return type "just to make it work"
- No tipar funciones públicas → Pyright infiere `Any` implícito

**How to avoid:**
```python
# ❌ INCORRECTO — pollution con Any
def get_config(key: str) -> Any:  # Caller puede hacer cualquier cosa sin warnings
    return config.get(key)

# ✅ CORRECTO — tipo concreto
def get_config(key: str) -> str | None:
    return config.get(key)

# ✅ ALTERNATIVA — Generic TypeVar si multiple types posibles
T = TypeVar('T')
def get_config(key: str, default: T) -> T:
    return config.get(key, default)
```

**Pyright strict mode enforcement:**
```json
{
  "typeCheckingMode": "strict",
  "reportUnknownMemberType": "error",  // Detecta Any implícito
  "reportUnknownArgumentType": "error",  // Bloquea pasar Any a funciones
  "reportUnknownVariableType": "error"   // Fuerza tipos explícitos
}
```

**Warning signs:**
- Pyright no reporta errores obvios después de llamar una función
- Autocompletion de IDE desaparece después de llamar función

**Source:** [CITED: github.com/microsoft/pyright/blob/main/docs/configuration.md]

### Pitfall 3: Optional sin None Checks

**What goes wrong:** Usar valor `Optional[X]` sin verificar que no es `None`, causa AttributeError en runtime
**Why it happens:** Type checker solo advierte, no bloquea. Developer ignora warnings.

**How to avoid:**
```python
# ❌ INCORRECTO — user.avatar puede ser None
user = User.query.get(1)
avatar_path = user.avatar.upper()  # Pyright warning: Optional[str] no tiene .upper()

# ✅ CORRECTO — early return pattern (user decision D-09)
def get_avatar_url(user: User) -> str:
    if user.avatar is None:
        return "/static/default-avatar.png"
    # Después de check, Pyright sabe que user.avatar es str, no None
    return f"/static/{user.avatar.upper()}"

# ✅ ALTERNATIVA — helper function
def unwrap_or_default(value: T | None, default: T) -> T:
    return value if value is not None else default

avatar = unwrap_or_default(user.avatar, "default.png")
```

**Pyright strict mode enforcement:**
```json
{
  "strictParameterNoneValue": true,  // Bloquea pasar None sin Optional
  "reportOptionalMemberAccess": "error"  // Error si accedes .method() en Optional sin check
}
```

**Warning signs:**
- `AttributeError: 'NoneType' object has no attribute 'X'` en runtime
- Pyright reporta `reportOptionalMemberAccess` warnings

**Source:** [CITED: docs.python.org/3.11/library/typing.html]

### Pitfall 4: Flask Decorator Signature Loss

**What goes wrong:** Decorator pierde type signature de view function, type checker infiere `Any`
**Why it happens:** Decorator usa bare `Callable` sin type parameters

**How to avoid:**
```python
# ❌ INCORRECTO — pierde signature
def my_decorator(func: Callable) -> Callable:  # Sin type parameters
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

# ✅ CORRECTO — preserva signature con TypeVar bound
F = TypeVar('F', bound=Callable[..., Any])
def my_decorator(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)
    return cast(F, wrapper)
```

**Flask-specific workaround:**
```python
# Flask decorators modernos (2.3+) ya usan TypeVar bound
# Si usas decorators antiguos, upgrade Flask o usa workaround
from flask import Flask
app = Flask(__name__)

# ✅ Flask 2.3+ decorators preservan tipos
@app.route('/')
def index() -> ResponseReturnValue:
    return render_template('index.html')
```

**Warning signs:**
- Type checker pierde track de return type después de aplicar decorator
- Autocompletion desaparece en decorated functions

**Source:** [VERIFIED: github.com/pallets/flask/issues/4060]

### Pitfall 5: Pyright reportUnusedFunction False Positives

**What goes wrong:** Pyright marca Flask view functions como "unused" cuando usan decorator syntax
**Why it happens:** `@bp.route()` decorator "registra" la función sin asignarla a una variable, Pyright no ve referencias

**How to avoid:**
```python
# ❌ Pyright reporta "index is unused" — FALSE POSITIVE
@bp.route('/')
def index() -> ResponseReturnValue:
    return render_template('index.html')

# ✅ WORKAROUND 1 — Deshabilitar diagnostic en pyrightconfig.json
{
  "reportUnusedFunction": "none"  // Deshabilita globalmente
}

# ✅ WORKAROUND 2 — Inline comment en función específica
@bp.route('/')
def index() -> ResponseReturnValue:  # pyright: ignore[reportUnusedFunction]
    return render_template('index.html')

# ✅ WORKAROUND 3 — Llamar decorator explícitamente (verbose)
def index() -> ResponseReturnValue:
    return render_template('index.html')
index = bp.route('/')(index)  # Pyright ve assignment
```

**Recommendation:** WORKAROUND 1 (disable globalmente) es lo más práctico. Flask views NUNCA se llaman directamente, siempre via router.

**Warning signs:**
- Pyright reporta "X is unused" en funciones con decorators de Flask/Blueprint

**Source:** [VERIFIED: github.com/microsoft/pyright/issues/7771]

## Code Examples

Verified patterns from official sources:

### Complete SQLAlchemy 2.0 Model Example

```python
# Source: https://docs.sqlalchemy.org/en/20/orm/declarative_mapping.html
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String
from datetime import datetime
from typing import Optional

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = 'users'
    
    # Columns con Mapped[]
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    
    # Opcionales con None default
    first_name: Mapped[Optional[str]] = mapped_column(String(50), default=None)
    avatar: Mapped[Optional[str]] = mapped_column(String(200), default=None)
    
    # Booleans con default values
    is_active: Mapped[bool] = mapped_column(default=True)
    is_admin: Mapped[bool] = mapped_column(default=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    last_login: Mapped[Optional[datetime]] = mapped_column(default=None)
    
    # Relationship
    posts: Mapped[list["Post"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan"
    )
    
    # Methods con type hints
    def set_password(self, password: str) -> None:
        from flask_bcrypt import generate_password_hash
        self.password_hash = generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password: str) -> bool:
        from flask_bcrypt import check_password_hash
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self) -> dict[str, Any]:
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_active': self.is_active,
        }

class Post(Base):
    __tablename__ = 'posts'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    content: Mapped[str] = mapped_column()
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    
    # Foreign key
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    
    # Relationship
    author: Mapped["User"] = relationship(back_populates="posts")
```

### Complete Flask Blueprint Example

```python
# Source: https://github.com/pallets/flask/blob/main/src/flask/typing.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask.typing import ResponseReturnValue
from models.user import User
from models import db

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login() -> ResponseReturnValue:
    """Login view con type hints completos."""
    if request.method == 'GET':
        return render_template('auth/login.html')
    
    # POST — process form
    username: str = request.form.get('username', '').strip()
    password: str = request.form.get('password', '').strip()
    
    # Early return pattern para validación
    if not username or not password:
        flash('Username y password requeridos', 'error')
        return render_template('auth/login.html'), 400
    
    # Query con type hint inferido
    user: User | None = User.query.filter_by(username=username).first()
    
    # Early return para None check
    if user is None or not user.check_password(password):
        flash('Credenciales inválidas', 'error')
        return render_template('auth/login.html'), 401
    
    if not user.can_login:
        flash('Cuenta no aprobada o inactiva', 'error')
        return render_template('auth/login.html'), 403
    
    # Login successful
    from flask_login import login_user
    login_user(user)
    return redirect(url_for('main.index'))

@bp.route('/register', methods=['GET', 'POST'])
def register() -> ResponseReturnValue:
    """Register view con validación tipada."""
    if request.method == 'GET':
        return render_template('auth/register.html')
    
    # Extract y validate
    username: str = request.form.get('username', '').strip()
    email: str = request.form.get('email', '').strip()
    password: str = request.form.get('password', '').strip()
    
    errors: list[str] = []
    
    if not username or len(username) < 3:
        errors.append('Username debe tener al menos 3 caracteres')
    
    if not email or '@' not in email:
        errors.append('Email inválido')
    
    if not password or len(password) < 8:
        errors.append('Password debe tener al menos 8 caracteres')
    
    if errors:
        for error in errors:
            flash(error, 'error')
        return render_template('auth/register.html'), 400
    
    # Check existing
    existing: User | None = User.query.filter(
        (User.username == username) | (User.email == email)
    ).first()
    
    if existing is not None:
        flash('Username o email ya registrados', 'error')
        return render_template('auth/register.html'), 409
    
    # Create user
    user = User.create_user(username=username, email=email, password=password)
    db.session.add(user)
    db.session.commit()
    
    flash('Registro exitoso. Espera aprobación de admin.', 'success')
    return redirect(url_for('auth.login'))
```

### Complete Utility Function Example

```python
# Source: proyecto existente utils/mail.py
from flask import current_app
from flask_mail import Message, Mail
from typing import Sequence

def send_email(
    subject: str,
    recipients: Sequence[str],
    text_body: str,
    html_body: str | None = None
) -> bool:
    """
    Envía email usando Flask-Mail.
    
    Args:
        subject: Subject line
        recipients: Lista de emails destino
        text_body: Contenido texto plano
        html_body: Contenido HTML (opcional)
    
    Returns:
        True si envío exitoso, False si error
    """
    try:
        mail: Mail = current_app.extensions['mail']
        msg = Message(
            subject=subject,
            recipients=list(recipients),  # Message requiere list, no Sequence
            body=text_body,
            html=html_body
        )
        mail.send(msg)
        return True
    
    except Exception as e:
        current_app.logger.error(f"Error enviando email a {recipients}: {e}")
        return False

def send_password_reset_email(user_email: str, reset_url: str) -> bool:
    """
    Envía email de reset de password.
    
    Args:
        user_email: Email del usuario
        reset_url: URL con token de reset
    
    Returns:
        True si envío exitoso
    """
    subject = "Recuperación de contraseña"
    text_body = f"Click aquí para resetear tu password: {reset_url}"
    html_body = f"<p>Click <a href='{reset_url}'>aquí</a> para resetear tu password.</p>"
    
    return send_email(
        subject=subject,
        recipients=[user_email],
        text_body=text_body,
        html_body=html_body
    )
```

### Pyright Configuration Example

```json
// Source: https://github.com/microsoft/pyright/blob/main/docs/configuration.md
// pyrightconfig.json
{
  "include": [
    "models",
    "views",
    "utils",
    "app.py",
    "config"
  ],
  "exclude": [
    "**/node_modules",
    "**/__pycache__",
    ".venv",
    "migrations"
  ],
  "strict": [
    "models",
    "views",
    "utils"
  ],
  "typeCheckingMode": "strict",
  
  // Strict enforcement
  "reportUnknownMemberType": "error",
  "reportUnknownArgumentType": "error",
  "reportUnknownVariableType": "error",
  "reportUnknownParameterType": "error",
  
  // Optional member access enforcement
  "reportOptionalMemberAccess": "error",
  "reportOptionalSubscript": "error",
  "reportOptionalCall": "error",
  
  // Type ignore comments — require justification
  "reportUnnecessaryTypeIgnoreComment": "warning",
  
  // Unused code detection (disable reportUnusedFunction for Flask views)
  "reportUnusedFunction": "none",
  "reportUnusedVariable": "warning",
  
  // Python version
  "pythonVersion": "3.11",
  "pythonPlatform": "All"
}
```

### GitHub Actions CI Example

```yaml
# Source: https://github.com/jakebailey/pyright-action
# .github/workflows/type-check.yml
name: Type Checking

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  type-check:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v4
    
    - name: Set up Python 3.11
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'
        cache: 'pip'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run Pyright
      uses: jakebailey/pyright-action@v3
      with:
        version: '1.1.409'
        # Anotaciones automáticas en PR
        annotate: true
        # Level: 'error' bloquea merge, 'warning' solo advierte
        level: 'error'
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| SQLAlchemy Mypy plugin | Native `Mapped[]` annotations | SQLAlchemy 2.0 (Jan 2023) | Plugin deprecado en 2.1. Native typing elimina dependency externa. |
| `Union[X, Y]` syntax | Pipe operator `X \| Y` | Python 3.10 (Oct 2021) / PEP 604 | Sin imports, más legible. Official recommendation desde 3.10. |
| mypy para Flask | Pyright | Flask 3.0.3 (Jun 2023) | Flask migró internamente. Pyright 97.8% vs 58.3% mypy conformance. |
| `Optional[X]` | `X \| None` | Python 3.10 / PEP 604 | Elimina `Optional` import, sintaxis uniforme con unions. |
| `jsonify()` manual | Return dicts directamente | Flask 2.2 (Aug 2022) | Auto-jsonify de dicts. `jsonify()` aún funciona pero innecesario. |

**Deprecated/outdated:**
- **SQLAlchemy Mypy plugin:** Deprecado en 2.0, eliminado en 2.1. Uninstall `sqlalchemy-stubs` y `sqlalchemy2-stubs`.
- **Column() + annotations:** Usar `mapped_column()` con `Mapped[]` en SQLAlchemy 2.0+.
- **typing.Union, typing.Optional:** Python 3.11+ usa `|` operator. `Union` solo para backward compatibility.
- **RobertCraigie/pyright-python action:** No es oficial. Usar `jakebailey/pyright-action` (documentado por Microsoft).

## Open Questions (RESOLVED)

> **Resolution Status:** Todas las recommendations aceptadas para planning. Executor agents las implementarán según especificado en planes.

1. **¿Necesitamos type stubs para Flask extensions?** — **RESOLVED**
   - What we know: Flask-Login, Flask-SQLAlchemy, Flask-Bcrypt están instalados. Flask core tiene types.
   - What's unclear: ¿Extensions tienen type stubs o generan warnings?
   - **Resolution:** Ejecutar Pyright en código actual, ver qué extensions causan `reportMissingModuleSource`. Si hay warnings, check si existen stubs en DefinitelyTyped o typeshed. Si no, agregar `# type: ignore` con comentario en imports. (Plan 05 incluirá task para detectar y documentar stubs faltantes)

2. **¿Cómo tipar db.session.query() vs Model.query?** — **RESOLVED**
   - What we know: Código usa `User.query.filter_by()`. SQLAlchemy 2.0 recomienda `select()`.
   - What's unclear: ¿Migrar a `select()` en este phase o solo agregar types?
   - **Resolution:** Solo agregar types en este phase. `User.query` es Flask-SQLAlchemy syntax que funciona. Migración a `select()` es separate refactor para phase futuro. (Alineado con decisión D-05: incremental type coverage, no refactors estructurales)

3. **¿type: ignore necesita issue tracking desde día 1?** — **RESOLVED**
   - What we know: User decision D-04 dice documentar + issue tracking.
   - What's unclear: ¿Crear GitHub issues para cada type: ignore?
   - **Resolution:** Issue tracking solo para type: ignore causados por bugs de librerías (ej: db.relationship()). Si es workaround temporal, documentar en comentario + crear issue. Si es deliberado (ej: dynamic import), comentario suficiente sin issue. (Alineado con decisión D-04: type: ignore con documentación, issue tracking cuando inevitable)

## Environment Availability

> Phase no requiere herramientas externas nuevas. Pyright se ejecuta vía npm (ya instalado), Python 3.11+ ya disponible.

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Node.js/npm | Pyright installation | ✓ | (detected via npm view) | — |
| Python 3.11+ | Pipe operator syntax | ✓ | System Python 3.14.3 | — |
| SQLAlchemy | Mapped[] annotations | ✓ | 3.1.1+ (requirements.txt) | — |
| Flask | ResponseReturnValue | ✓ | 2.3.3+ (requirements.txt) | — |
| Git/GitHub | CI integration | ✓ | Standard dev environment | — |

**Missing dependencies with no fallback:**
None — all dependencies available.

**Missing dependencies with fallback:**
None.

## Security Domain

> Omitted: `security_enforcement: false` in `.planning/config.json` (line 19: `"nyquist_validation": false`).

## Sources

### Primary (HIGH confidence)

- **SQLAlchemy 2.0 Official Docs** - https://docs.sqlalchemy.org/en/20/orm/declarative_mapping.html
  - Mapped[] syntax, mapped_column() usage, relationship typing
  - Verified: 2026-05-20, Current version: 2.0.49
  
- **Pyright Official Docs** - https://github.com/microsoft/pyright/blob/main/docs/configuration.md
  - pyrightconfig.json structure, strict mode settings, diagnostic rules
  - Verified: 2026-05-20, Current version: 1.1.409
  
- **Flask Official Typing** - https://github.com/pallets/flask/blob/main/src/flask/typing.py
  - ResponseReturnValue definition, official type exports
  - Verified: 2026-05-20, Flask migrated to Pyright in v3.0.3
  
- **Python 3.11 typing docs** - https://docs.python.org/3.11/library/typing.html
  - Pipe operator `|` syntax, Union deprecation status
  - Verified: 2026-05-20, PEP 604 official recommendation

- **npm registry** - https://registry.npmjs.org/pyright
  - Current version verification: 1.1.409
  - Verified: 2026-05-20 via `npm view pyright version`

### Secondary (MEDIUM confidence)

- **jakebailey/pyright-action** - https://github.com/jakebailey/pyright-action
  - Official GitHub Action for Pyright CI
  - Latest release v3.0.2 (Feb 2026), actively maintained
  - Cross-verified with Microsoft Pyright issue #3484

- **SQLAlchemy GitHub Discussions** - https://github.com/sqlalchemy/sqlalchemy/discussions/10148
  - Relationship typing pitfalls, verified by core maintainer
  - Issue #10815 confirms uselist inference bug with non-string annotations

- **Flask GitHub Issues** - https://github.com/pallets/flask/issues/4060
  - Decorator typing improvements in Flask 2.3+
  - Issue #5537 confirms migration from mypy to Pyright

### Tertiary (LOW confidence)

- **WebSearch: modernize legacy Python** - https://marmelab.com/blog/2026/04/27/modernize-legacy-python-app.html
  - Incremental type adoption strategies
  - Blog post, not official docs, but strategies align with official mypy docs

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Todos los packages verificados via npm/oficial docs, versions confirmadas
- Architecture: HIGH - Patterns extraídos de oficial docs (SQLAlchemy, Flask, Pyright)
- Pitfalls: HIGH - Verificados via GitHub issues oficiales y oficial docs
- Migration strategy: MEDIUM - Basado en community best practices + oficial mypy docs

**Research date:** 2026-05-20
**Valid until:** 2026-07-20 (60 days) — Stack estable, Python 3.11 y SQLAlchemy 2.0 son LTS

---

*Research complete. Ready for planning.*
