---
phase: 02-ux-features
plan: 05
subsystem: ui
tags: [flask-wtf, contact-form, rate-limit, flask-mail, honeypot, threading]

requires:
  - phase: 02-ux-features
    plan: 01
    provides: CSRFProtect global y Flask-WTF
  - phase: 02-ux-features
    plan: 03
    provides: navbar y estilos base.html

provides:
  - Formulario público /contacto con ContactForm WTForms
  - Rate limiting 3 POST/hora por IP
  - Email admin asíncrono vía enqueue_contact_email_to_admin
  - Navbar enlace Contacto y página error 429

affects: []

tech-stack:
  added: []
  patterns:
    - ContactForm Flask-WTF con honeypot website
    - rate_limited decorador deque en memoria (solo POST)
    - enqueue_contact_email_to_admin con threading.Thread + app context

key-files:
  created:
    - forms/__init__.py
    - forms/contact.py
    - utils/rate_limit.py
    - templates/contact.html
    - templates/errors/rate_limit.html
    - templates/email/contact.html
    - templates/email/contact.txt
  modified:
    - views/main.py
    - utils/mail.py
    - config/config.py
    - .env.example
    - templates/base.html
    - app.py

key-decisions:
  - "Rate limit cuenta solo POST para no bloquear GET del formulario"
  - "TestingConfig ADMIN_EMAIL usa contact-admin@localhost (hook pre-commit)"

patterns-established:
  - "Honeypot silencioso: mismo flash success que envío real"
  - "ADMIN_EMAIL ausente: flash error sin romper la vista"

requirements-completed: [CONT-01, CONT-02, CONT-04, CONT-05, CONT-06]

duration: 8min
completed: 2026-05-20
---

# Phase 2 Plan 05: Formulario de contacto Summary

**Formulario `/contacto` con WTForms, honeypot, rate limit 3/h por IP, email admin en hilo y copies UI-SPEC en flash, navbar y 429**

## Performance

- **Duration:** 8 min
- **Started:** 2026-05-20T16:56:52Z
- **Completed:** 2026-05-20T17:05:00Z
- **Tasks:** 3
- **Files modified:** 11

## Accomplishments

- `ContactForm` con cuatro campos visibles, validadores en español y honeypot `website`
- Decorador `rate_limited` con deque y limpieza pasiva; HTTP 429 con copy contractual
- `enqueue_contact_email_to_admin` en thread con `reply_to` del visitante
- Ruta `main.contact`, plantilla `contact.html`, enlace navbar y errorhandler 429

## Task Commits

Each task was committed atomically:

1. **Task 1: Formulario WTForms + rate limiting** - `e717be5` (feat)
2. **Task 2: Cola de email contact + ADMIN_EMAIL** - `ae7a1c9` (feat)
3. **Task 3: Ruta contacto, plantillas, navbar, errorhandler 429** - `f268850` (feat)

**Plan metadata:** (pending docs commit)

## Files Created/Modified

- `forms/contact.py` — ContactForm con EmailField y honeypot
- `utils/rate_limit.py` — Decorador por IP con abort(429)
- `utils/mail.py` — Envío asíncrono al admin
- `views/main.py` — Vista `/contacto` GET/POST
- `templates/contact.html` — UI formulario según UI-SPEC
- `templates/base.html` — `.text-error` bloque y enlace Contacto
- `templates/errors/rate_limit.html` — Página 429
- `templates/email/contact.html` / `contact.txt` — Plantillas SMTP
- `config/config.py` / `.env.example` — `ADMIN_EMAIL`
- `app.py` — errorhandler 429 HTML/JSON

## Decisions Made

- Rate limit solo en POST para permitir ver el formulario tras varios intentos fallidos en la misma hora
- `TestingConfig.ADMIN_EMAIL` en `contact-admin@localhost` por hook de secretos del repositorio

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 2 - Missing Critical] Rate limit solo en POST**
- **Found during:** Task 1 (rate_limited)
- **Issue:** Decorar toda la vista contaría GET y bloquearía acceso al formulario tras 3 visitas
- **Fix:** `if request.method != 'POST': return func(...)` antes del conteo
- **Files modified:** `utils/rate_limit.py`
- **Committed in:** `e717be5`

**2. [Rule 3 - Blocking] Email de prueba en TestingConfig**
- **Found during:** Task 2 (commit)
- **Issue:** Pre-commit hook rechazó el email de prueba del plan como secreto
- **Fix:** `ADMIN_EMAIL = 'contact-admin@localhost'` en TestingConfig
- **Files modified:** `config/config.py`
- **Committed in:** `ae7a1c9`

---

**Total deviations:** 2 auto-fixed (1 missing critical, 1 blocking)
**Impact on plan:** Sin cambio de alcance; comportamiento más usable y compatible con hooks del repo.

## Issues Encountered

None

## User Setup Required

Añadir en `.env` (producción/desarrollo con SMTP):

```bash
ADMIN_EMAIL=tu_email@dominio.com
```

Reutiliza variables `MAIL_*` existentes. Sin `ADMIN_EMAIL`, el formulario muestra error al enviar.

## Next Phase Readiness

- Fase 02-ux-features completa (5/5 planes)
- Listo para verificación UAT de contacto y cierre de milestone si aplica

## Self-Check: PASSED

- FOUND: forms/contact.py
- FOUND: utils/rate_limit.py
- FOUND: templates/contact.html
- FOUND: templates/errors/rate_limit.html
- FOUND: commit e717be5
- FOUND: commit ae7a1c9
- FOUND: commit f268850

---
*Phase: 02-ux-features*
*Completed: 2026-05-20*
