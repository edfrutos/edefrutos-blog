# Retrospective: Flask Blog CMS

## Milestone: v1.0 — Type Safety & UX Enhancements

**Shipped:** 2026-05-20  
**Phases:** 3 | **Plans:** 12

### What Was Built

- Fundación type-safe (Pyright strict, SQLAlchemy 2.0, CI)
- UX: imágenes destacadas, contacto, CSRF, optimización de uploads
- Email: cola unificada, health endpoints, Gmail documentado

### What Worked

- Fases en olas con planes GSD ejecutables en paralelo (02-01 + 02-02)
- Patrones reutilizados entre fases (Flask-WTF, threading mail)
- Verificación post-ejecución detectó CSRF y `ADMIN_EMAIL` antes de producción

### What Was Inefficient

- `REQUIREMENTS.md` desincronizado (TYPE-* sin marcar hasta el cierre)
- Phase 3 sin PLAN.md formal — implementación directa
- Hook pre-commit sensible a patrones en archivos de verificación funcional

### Patterns Established

- `enqueue_message()` para todo SMTP async
- `ADMIN_EMAIL` con fallback a `MAIL_USERNAME`
- CSRF: `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`

### Key Lessons

- Configurar `ADMIN_EMAIL` explícitamente en `.env.example` evita falsos positivos de “contacto OK”
- Revisión de código post-fase encontró bugs críticos que tests no cubrían
- Milestone audit antes de `complete-milestone` reduce deuda de documentación

## Milestone: v1.3 — E2E & Browser Confidence

**Shipped:** 2026-05-21  
**Phases:** 3 | **Plans:** 7

### What Was Built

- Playwright en repo con suite separada (`tests/e2e/`, marcador `e2e`)
- E2E: smoke, login admin, publicar post, formulario contacto
- GitHub Actions `e2e.yml` headless en PRs

### What Worked

- Reutilizar patrones de integración HTTP (CSRF, mock mail, seed admin)
- Servidor Werkzeug efímero evita acoplar E2E al puerto de desarrollo
- Job CI paralelo mantiene gates existentes intactos

### What Was Inefficient

- Intento inicial de `fill()` en input CSRF hidden (Playwright exige visibilidad)
- `gsd-tools audit-open` / `milestone complete` con bug en runtime Node 25
- Fase 12 ejecutada sin planes previos (planes creados inline en execute)

### Patterns Established

- Login E2E: solo username/password + submit (token hidden automático)
- Comando E2E: `pytest -o addopts="-ra" -m e2e tests/e2e/`
- CI: `playwright install --with-deps chromium`

### Key Lessons

- Browser tests deben confiar en el DOM del formulario, no re-escribir campos hidden
- Documentar conflicto `addopts` vs `-m e2e` en README evita confusión local/CI

## Cross-Milestone Trends

| Milestone | Phases | Plans | Focus |
|-----------|--------|-------|-------|
| v1.3 | 3 | 7 | Playwright E2E + CI |
| v1.0 | 3 | 12 | Type safety + UX + Email |
