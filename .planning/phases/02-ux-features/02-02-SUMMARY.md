---
phase: 02-ux-features
plan: 02
subsystem: database
tags: [sqlalchemy, alembic, markdown, featured-image, flask-migrate]

requires:
  - phase: 02-ux-features
    provides: base CSRF y stack listo para extender modelos (plan 02-01)
provides:
  - extract_first_markdown_image_url() en utils/markdown_helpers.py
  - Columna nullable featured_image_url en posts con propiedad de resolución efectiva
  - to_dict() expone featured_image_url para consumidores API
  - Primera migración Flask-Migrate versionada en migrations/
affects: [02-03, 02-04, 02-05]

tech-stack:
  added: []
  patterns: [propiedad SQLAlchemy con backing column _manual_*, helper regex Markdown testable, Flask-Migrate init]

key-files:
  created:
    - utils/markdown_helpers.py
    - migrations/env.py
    - migrations/versions/c49e63ce076f_add_featured_image_url_to_posts.py
  modified:
    - models/post.py

key-decisions:
  - "Atributo Python _manual_featured_image_url mapeado a columna featured_image_url para evitar colisión con @property"
  - "Resolución efectiva: manual truthy > primera imagen Markdown; sin validación de esquema URL en esta fase (T-02-02-01)"
  - "Primera inicialización Flask-Migrate (flask db init) porque no existía carpeta migrations/"

patterns-established:
  - "Patrón featured_image_url: columna manual nullable + @property con fallback extract_first_markdown_image_url(content)"
  - "Patrón to_dict: incluir featured_image_url como URL efectiva, no el valor crudo de columna"

requirements-completed: [IMG-01]

duration: 8min
completed: 2026-05-20
---

# Fase 2 Plan 02: Imagen destacada en modelo Post — Resumen

**Columna nullable featured_image_url con resolución automática desde Markdown y migración Alembic inicial**

## Rendimiento

- **Duración:** 8 min
- **Iniciado:** 2026-05-20T18:50:00Z
- **Completado:** 2026-05-20T18:58:00Z
- **Tareas:** 2/2
- **Archivos modificados:** 7

## Logros

- Helper `extract_first_markdown_image_url()` con regex `!\[.*?\]\((.*?)\)` y manejo seguro de entradas vacías
- Modelo `Post` con columna `_manual_featured_image_url` y propiedad `featured_image_url` (manual > Markdown)
- `to_dict()` incluye `'featured_image_url'` con la URL efectiva para listado y API
- Primera migración Alembic aplicada en SQLite dev (`flask db upgrade`)

## Commits por tarea

1. **Task 1: Helper extract_first_markdown_image_url** — `eb4c91b` (feat)
2. **Task 2: Post — columna manual + propiedad + to_dict + migración** — `143389b` (feat)

**Metadatos del plan:** `4634795` (docs: complete plan)

## Archivos creados/modificados

- `utils/markdown_helpers.py` — Extracción de primera URL de imagen Markdown (IMG-01)
- `models/post.py` — Columna, propiedad, setter y clave en `to_dict()`
- `migrations/` — Bootstrap Flask-Migrate + revisión `c49e63ce076f`

## Decisiones tomadas

- Prefijo `_manual_` en el atributo Python para separar columna BD de la propiedad pública de resolución
- Sin `re.DOTALL` en el regex (comportamiento estándar, sin cruce de líneas en alt/url)
- Validación de esquemas URL (`javascript:` etc.) diferida a fase futura; admins son usuarios de confianza (T-02-02-01)

## Desviaciones del plan

### Auto-correcciones

**1. [Rule 3 - Blocking] Inicialización Flask-Migrate**
- **Encontrado durante:** Task 2 (migración)
- **Problema:** No existía carpeta `migrations/` en el repositorio
- **Corrección:** Ejecutado `flask db init` antes de `flask db migrate`
- **Archivos modificados:** `migrations/README`, `migrations/env.py`, `migrations/alembic.ini`, `migrations/script.py.mako`
- **Verificación:** `flask db migrate` y `flask db upgrade` exitosos
- **Commit:** `143389b`

**2. [Rule 2 - Missing Critical] Índice ix_users_reset_token en migración inicial**
- **Encontrado durante:** Task 2 (autogenerate Alembic)
- **Problema:** Alembic detectó drift del modelo User (índice en `reset_token` no reflejado en BD)
- **Corrección:** Incluido en la misma revisión inicial para alinear esquema con modelos
- **Archivos modificados:** `migrations/versions/c49e63ce076f_add_featured_image_url_to_posts.py`
- **Verificación:** `flask db upgrade` aplicado sin error
- **Commit:** `143389b`

---

**Total desviaciones:** 2 auto-corregidas (1 blocking, 1 drift de esquema)
**Impacto en el plan:** Necesarias para migraciones funcionales; sin cambio de alcance IMG-01/D-01.

## Problemas encontrados

Ninguno bloqueante. La migración autogenerada incluyó un índice adicional en `users.reset_token` por drift preexistente entre modelos y BD creada con `db.create_all()`.

## Configuración manual requerida

Ninguna — en producción ejecutar `flask db upgrade` tras desplegar.

## Preparación para siguiente plan

- `post.featured_image_url` disponible en plantillas y API para plan 02-03 (layout blog 40/60)
- Campo manual listo para formulario admin en plan 02-04

## Self-Check: PASSED

- FOUND: utils/markdown_helpers.py
- FOUND: models/post.py (con _manual_featured_image_url y featured_image_url)
- FOUND: migrations/versions/c49e63ce076f_add_featured_image_url_to_posts.py
- FOUND: eb4c91b
- FOUND: 143389b

---
*Fase: 02-ux-features*
*Completado: 2026-05-20*
