# Phase 4: Infraestructura pytest — Context

**Gathered:** 2026-05-20
**Status:** Ready for planning
**Source:** Roadmap + REQUIREMENTS (auto — sin discuss interactivo)

<domain>
## Phase Boundary

Entregar infraestructura pytest estándar: directorio `tests/`, `conftest.py` con fixtures, dependencias en `requirements.txt`, y la batería funcional actual (29 checks) ejecutable vía `pytest` sin pérdida de cobertura.

**Fuera de alcance en esta fase:** tests unitarios nuevos (fase 5), CI pytest en PRs (fase 6), cobertura ≥70%, mocks SMTP elaborados.

</domain>

<decisions>
## Implementation Decisions

### Configuración de app en tests
- Usar `create_app('testing')` con `TestingConfig` (SQLite en memoria, CSRF desactivado) — no `development`
- Fixtures recrean app por test o sesión según patrón pytest-flask recomendado en RESEARCH

### Estructura de directorios
- `tests/conftest.py` — fixtures compartidas
- `tests/integration/` — batería migrada desde `test_functional.py`
- Mantener `test_functional.py` como wrapper deprecado o eliminar tras migración (decisión en plan)

### Datos de prueba
- Reutilizar seed admin de `app.py` / credenciales documentadas en conftest
- Limpiar avatars/uploads de test como hace la suite actual

### Dependencias
- Añadir `pytest` y plugins mínimos (`pytest-cov` puede entrar en fase 4 o 5 — preferir fase 4 si no aumenta alcance)

### Claude's Discretion
- División en 1–3 PLAN.md (setup, migración, verificación)
- Nombres exactos de módulos de test y scope de fixture (function vs session)

</decisions>

<canonical_refs>
## Canonical References

- `.planning/ROADMAP.md` — Phase 4 success criteria
- `.planning/REQUIREMENTS.md` — TEST-01, TEST-02
- `test_functional.py` — suite a migrar
- `config/config.py` — `TestingConfig`
- `app.py` — `create_app`, `_seed_admin`
- `.planning/codebase/TESTING.md` — estado actual
</canonical_refs>
