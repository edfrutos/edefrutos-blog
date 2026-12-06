---
type: quick
slug: leeme-blog
created: 2026-12-06
origin: pendiente de quick scripts-arranque-imagen
---

# Quick: reescribir `LEEME.md` para el blog

## Problema

`LEEME.md` documentaba TaskFlow v2.1.0 (gestor de proyectos) y la imagen
`edefrutos/flask-app`, no este blog.

## Cambios

Guía rápida en español: qué incluye, arranque con Docker (`run_flask.sh`) y con
Python, primeros pasos, direcciones útiles, producción (`FLASK_ENV=production`,
`ADMIN_SEED_PASSWORD`, HTTPS, volumen) y problemas frecuentes. El detalle se
deja enlazado a `Flask Blog CMS.md` y `DEPLOY.md` para no duplicarlo.

## Verificación

Rutas, variables, nombres de botones y comandos contrastados con el código
(`views/`, `templates/admin/post_form.html`, `.env.example`, `run_flask.sh`).
