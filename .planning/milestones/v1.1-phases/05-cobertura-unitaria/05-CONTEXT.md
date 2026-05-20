# Phase 5: Cobertura unitaria — Context

**Gathered:** 2026-05-20
**Status:** Ready for planning
**Source:** Roadmap + REQUIREMENTS (auto)

<domain>
## Phase Boundary

Tests unitarios aislados para `models/` y utils críticos (`markdown_helpers`, `image_helpers`, `rate_limit`), con reporte de cobertura ≥70% en esas carpetas.

**Fuera de alcance:** CI pytest en PRs (fase 6), tests HTTP nuevos, cobertura de `views/`, `mail.py`, `wxr.py` (no requeridos para TEST-05/06).

</domain>

<decisions>
## Implementation Decisions

### Alcance de cobertura (TEST-06)
- Medir solo `models/` y `utils/` con umbral **≥70%** en `pytest --cov`
- Excluir de obligación de cobertura: `utils/mail.py`, `utils/wxr.py`, `utils/logging_config.py` (integración/fase 6 o deuda TYPE-06)

### Models (TEST-04)
- `User`: `set_password`/`check_password`, `generate_reset_token`/`verify_reset_token`/`clear_reset_token`, `can_login`, `to_dict`, `create_user`
- `Post`: `create_slug`, `tag_list`, `featured_image_url` (manual + markdown), `publish`/`unpublish`, `to_dict`

### Utils (TEST-05)
- `markdown_helpers`: extracción primera imagen Markdown
- `image_helpers`: `optimize_image_bytes_for_upload` tamaño/formato
- `rate_limit`: ventana y máximo de llamadas (sin HTTP)

### Fixtures
- Tests unitarios: `app` **function-scoped** + BD `:memory:` por test (no reutilizar module-scoped de integration)
- Reutilizar constantes de `tests/conftest.py` donde aplique

### Claude's Discretion
- 2–3 PLAN.md (models / utils / coverage gate)
- `.coveragerc` vs flags solo en `pytest.ini`
- `freezegun` vs `unittest.mock` para `rate_limit` y tokens con tiempo

</decisions>

<canonical_refs>
- `.planning/phases/04-infraestructura-pytest/04-02-SUMMARY.md`
- `tests/conftest.py`, `pytest.ini`
- `models/user.py`, `models/post.py`
- `utils/markdown_helpers.py`, `utils/image_helpers.py`, `utils/rate_limit.py`
</canonical_refs>
