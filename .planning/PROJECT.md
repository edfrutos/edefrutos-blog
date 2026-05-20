# Flask Blog CMS

## What This Is

Blog personal con CMS integrado donde las entradas se escriben en Markdown y se renderizan en HTML. Incluye panel de administración completo, sistema de autenticación con aprobación de usuarios, y capacidades de exportación a WordPress. El proyecto busca una base de código confiable y mantenible para seguir creciendo.

## Core Value

Código que inspire confianza — type-safe, predecible, fácil de extender. Si el código es confiable, construir nuevas funcionalidades es placentero en lugar de arriesgado.

## Requirements

### Validated

<!-- Capacidades que ya existen y funcionan -->

- ✓ Blog público con posts en Markdown — existing
- ✓ Paginación y sistema de etiquetas — existing
- ✓ Editor Markdown enriquecido (EasyMDE) con vista previa — existing
- ✓ Subida de imágenes al servidor desde el editor — existing
- ✓ Panel de administración para posts y usuarios — existing
- ✓ Sistema de autenticación con login/logout — existing
- ✓ Registro de usuarios con aprobación por admin — existing
- ✓ Perfiles de usuario con avatares — existing
- ✓ Recuperación de contraseña (implementado pero no configurado) — existing
- ✓ Exportación de posts a formato WXR (WordPress) — existing
- ✓ API REST pública para posts — existing
- ✓ Dockerizada con Gunicorn — existing

### Active

<!-- Scope actual — construyendo hacia estos objetivos -->

- [x] Type hints incrementales en models, views, utils — Validated in Phase 01: Type Hints Foundation
- [ ] Imagen destacada en listado de posts (primera imagen a la izquierda, título y resumen a la derecha)
- [ ] Formulario de contacto funcional con botón visible
- [ ] Sistema de email configurado con Gmail App Password para recuperación de contraseña

### Out of Scope

<!-- Boundaries explícitos — por qué no están en este milestone -->

- Suite de testing completa — Deferred. Primero establecer type safety, luego construir tests sobre base sólida.
- Migraciones con Flask-Migrate — Deferred. Schema es estable, no hay cambios frecuentes que justifiquen migraciones ahora.
- Cambio a PostgreSQL — Deferred. SQLite suficiente para tráfico actual, migrar cuando sea necesario.
- Structured logging con structlog — Deferred. Print statements funcionan para debugging actual.
- Forms con Flask-WTF — Deferred. Validación manual funciona, refactorizar cuando type hints estén completos.

## Context

**Brownfield project:** El blog ya está en producción con funcionalidades completas. Este milestone se centra en mejorar la base de código existente antes de agregar más capacidades.

**Stack técnico:** Python 3.11, Flask con Blueprint pattern, SQLAlchemy ORM, SQLite (dev) / PostgreSQL (prod potencial), Docker + Gunicorn, templates Jinja2.

**Estado actual:** Código funcional pero sin type hints, con validación manual de formularios, y configuración de email incompleta. Identificadas áreas de mejora en seguridad, testing y arquitectura (ver `.planning/codebase/CONCERNS.md`).

**Siguiente fase:** Una vez la base esté reforzada con type safety y las mejoras de UX implementadas (imagen destacada, contacto), el proyecto estará listo para funcionalidades más ambiciosas sin acumular deuda técnica.

## Constraints

- **Tech Stack:** Flask + SQLAlchemy — Mantener. No migrar a otro framework.
- **Database:** SQLite para desarrollo, PostgreSQL solo si se requiere escalabilidad.
- **Python:** 3.11+ — Aprovechar type hints modernos.
- **Deployment:** Docker + Gunicorn — Mantener estrategia actual.
- **Editor:** EasyMDE — No cambiar, los usuarios ya lo conocen.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Type hints antes que testing | Type safety facilita escribir tests después. Tests sobre código sin tipos son más frágiles. | — Pending |
| Incremental type coverage | Empezar por models/views críticos, expandir gradualmente. Evita reescribir todo de golpe. | — Pending |
| Gmail App Password para email | Solución simple y confiable. No requiere servidor SMTP propio. Documentado en README. | — Pending |
| Image destacada desde Markdown | Extraer primera imagen del contenido en lugar de campo separado. Menos cambios al schema. | — Pending |

## Evolution

Este documento evoluciona en transiciones de fase y límites de milestone.

**Después de cada transición de fase** (via `/gsd-transition`):
1. ¿Requisitos invalidados? → Mover a Out of Scope con razón
2. ¿Requisitos validados? → Mover a Validated con referencia de fase
3. ¿Nuevos requisitos emergieron? → Agregar a Active
4. ¿Decisiones para registrar? → Agregar a Key Decisions
5. ¿"What This Is" sigue siendo preciso? → Actualizar si hay deriva

**Después de cada milestone** (via `/gsd-complete-milestone`):
1. Revisión completa de todas las secciones
2. Verificación de Core Value — ¿sigue siendo la prioridad correcta?
3. Auditoría de Out of Scope — ¿razones aún válidas?
4. Actualizar Context con el estado actual

---
*Last updated: 2026-05-20 after Phase 01 completion*
