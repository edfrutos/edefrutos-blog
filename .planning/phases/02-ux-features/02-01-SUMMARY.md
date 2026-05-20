---
phase: 02-ux-features
plan: 01
subsystem: security
tags: [flask-wtf, csrf, easymde, jinja2]

requires:
  - phase: 01-type-hints-foundation
    provides: base de código tipada y estable para extender seguridad
provides:
  - CSRFProtect global activo en la aplicación Flask
  - Tokens {{ csrf_token() }} en todos los formularios POST HTML existentes
  - Cabecera X-CSRFToken para upload EasyMDE same-origin
  - api_bp exento de CSRF con justificación documentada
affects: [02-02, 02-03, 02-04, 02-05]

tech-stack:
  added: [Flask-WTF>=1.3.0]
  patterns: [CSRFProtect global, csrf.exempt(api_bp), meta csrf-token + X-CSRFToken en fetch]

key-files:
  created: []
  modified:
    - requirements.txt
    - app.py
    - config/config.py
    - templates/auth/*.html
    - templates/admin/dashboard.html
    - templates/admin/user_edit.html
    - templates/admin/users.html
    - templates/admin/post_form.html
    - templates/post_detail.html

key-decisions:
  - "api_bp exento: endpoints JSON/CORS sin formularios HTML del CMS (T-02-01-04)"
  - "WTF_CSRF_SSL_STRICT=False solo en DevelopmentConfig para HTTP local"
  - "TestingConfig mantiene WTF_CSRF_ENABLED=False para tests existentes"

patterns-established:
  - "Patrón formulario: {{ csrf_token() }} como primer hijo de cada <form method=\"POST\">"
  - "Patrón AJAX admin: meta name=csrf-token + headers X-CSRFToken en fetch same-origin"

requirements-completed: [CONT-03]

duration: 12min
completed: 2026-05-20
---

# Fase 2 Plan 01: Protección CSRF global — Resumen

**CSRFProtect con Flask-WTF en toda la superficie HTML del CMS, upload EasyMDE con X-CSRFToken y API JSON exenta documentada**

## Rendimiento

- **Duración:** 12 min
- **Iniciado:** 2026-05-20T16:50:00Z
- **Completado:** 2026-05-20T17:02:00Z
- **Tareas:** 3/3
- **Archivos modificados:** 13

## Logros

- Protección CSRF global activada con `CSRFProtect(app)` y dependencia `Flask-WTF>=1.3.0`
- Todos los formularios POST HTML de auth/admin incluyen `{{ csrf_token() }}` (14 instancias en 9 plantillas)
- Upload de imágenes EasyMDE envía token vía meta + cabecera `X-CSRFToken` sin exempt de `/admin/upload-image`
- Blueprint `api_bp` exento explícitamente para POST JSON programáticos

## Commits por tarea

1. **Task 1: Dependencias y CSRFProtect en factory** — `4f575ce` (feat)
2. **Task 2: Tokens CSRF en todos los formularios POST HTML** — `c3e3c5a` (feat)
3. **Task 3: EasyMDE upload — meta CSRF y cabecera X-CSRFToken** — `1c821d8` (feat)

**Metadatos del plan:** pendiente (commit docs tras este archivo)

## Archivos creados/modificados

- `requirements.txt` — Añadido Flask-WTF>=1.3.0
- `app.py` — CSRFProtect, `csrf.exempt(api_bp)`, comentario de justificación API
- `config/config.py` — `WTF_CSRF_SSL_STRICT = False` en desarrollo
- `templates/auth/*.html` — Tokens en login, registro, recuperación, perfil (×2)
- `templates/admin/dashboard.html` — Tokens en forms inline publicar/eliminar
- `templates/admin/users.html` — Tokens en 4 acciones inline por usuario
- `templates/admin/user_edit.html` — Token en formulario de edición
- `templates/admin/post_form.html` — Meta CSRF, token en form, cabecera en fetch
- `templates/post_detail.html` — Token en toggle publicar desde detalle

## Decisiones tomadas

- Eximir `api_bp` porque consume JSON/CORS y no comparte la política de formularios HTML con cookie de sesión del CMS
- Mantener `TestingConfig.WTF_CSRF_ENABLED = False` para no romper tests funcionales existentes
- Relajar `WTF_CSRF_SSL_STRICT` solo en desarrollo para HTTP local sin HTTPS

## Desviaciones del plan

Ninguna — el plan se ejecutó tal como estaba escrito.

## Problemas encontrados

- El primer intento de commit falló porque había archivos `.planning/` en stage con patrones que dispara el hook de secretos; se hizo `git reset` de `.planning/` y el commit de código pasó correctamente.

## Configuración manual requerida

Ninguna — ejecutar `pip install -r requirements.txt` (o reinstalar venv) en despliegues que aún no tengan Flask-WTF.

## Preparación para la siguiente fase

- CONT-03 cumplido a nivel aplicación; los planes 02-02 en adelante pueden asumir CSRF activo en formularios nuevos (`{{ csrf_token() }}` o `FlaskForm`)
- El formulario `/contacto` (plan 02-05) heredará la protección global automáticamente

## Self-Check: PASSED

- FOUND: `.planning/phases/02-ux-features/02-01-SUMMARY.md`
- FOUND: commit `4f575ce`
- FOUND: commit `c3e3c5a`
- FOUND: commit `1c821d8`

---
*Fase: 02-ux-features*
*Completado: 2026-05-20*
