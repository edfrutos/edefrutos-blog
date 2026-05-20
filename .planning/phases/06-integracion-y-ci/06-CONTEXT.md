# Phase 6: Integración y CI — Context

**Gathered:** 2026-05-20
**Status:** Ready for planning
**Source:** Roadmap + REQUIREMENTS (auto)

<domain>
## Phase Boundary

Tests de integración HTTP adicionales (login, CSRF, contacto, health) con email mockeado, más workflow GitHub Actions que ejecuta pytest en cada PR.

**Fuera de alcance:** E2E Playwright (TEST-10), cobertura views/, endurecimiento Pyright TYPE-06 (opcional si queda tiempo).

</domain>

<decisions>
## Implementation Decisions

### CSRF en integración (TEST-07)
- Usar `create_app('testing')` pero **habilitar CSRF** en tests dedicados (`WTF_CSRF_ENABLED=True` vía fixture o sub-app config override)
- Verificar POST sin token → 400; POST con token válido → éxito
- API blueprint ya exempt (`csrf.exempt(api_bp)`) — no romper tests API existentes

### Email mock (TEST-08)
- Mockear `utils.mail.enqueue_message` o `threading.Thread` para no enviar SMTP real
- Assert: llamada con `context='contact_form'` y recipients incluyen `ADMIN_EMAIL`
- No depender de credenciales SMTP en CI

### Health (TEST-09)
- `/health` con config válida (TestingConfig + ADMIN_EMAIL) → 200, bloque `email`
- `/health` sin ADMIN_EMAIL (override config) → `degraded` o equivalente
- `/health/email` sin credenciales SMTP → 503 misconfigured
- `?probe=1` **no** en CI por defecto (evita red SMTP); opcional test con mock de `smtplib`

### CI GitHub Actions (TEST-03)
- Nuevo workflow `.github/workflows/tests.yml` (o `pytest.yml`) en push/PR a `main`
- Pasos: checkout, Python 3.11, pip install -r requirements.txt, `pytest tests/ --cov --cov-fail-under=70`
- Paralelo al workflow `type-check` existente

### Fixtures
- Reutilizar `tests/conftest.py` para cliente; añadir fixtures en `tests/integration/conftest.py` si hace falta (csrf client, mail mock)

### Claude's Discretion
- 2–3 PLAN.md (integration tests / CI workflow)
- División contacto+csrf vs health+mail vs CI

</decisions>

<canonical_refs>
- `.planning/phases/05-cobertura-unitaria/05-03-SUMMARY.md`
- `tests/conftest.py`, `tests/integration/test_functional.py`
- `views/auth.py`, `views/main.py`, `app.py` (health)
- `utils/mail.py`
- `.github/workflows/type-check.yml`
- `.coveragerc`
</canonical_refs>
