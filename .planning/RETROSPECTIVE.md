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

## Cross-Milestone Trends

| Milestone | Phases | Plans | Focus |
|-----------|--------|-------|-------|
| v1.0 | 3 | 12 | Type safety + UX + Email |
