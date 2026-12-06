---
type: quick
slug: scripts-arranque-imagen
created: 2026-12-06
origin: revisión de pasos manuales tras /code-review 7c02351
---

# Quick: `start.sh` y `run_flask.sh` arrancan la imagen correcta

## Problema

- Ambos scripts ejecutan `edefrutos/flask-app:latest`, imagen de otra app
  (TaskFlow), no `edefrutos/edefrutos-blog`.
- La imagen trae `FLASK_ENV=production` (cookies `Secure`): en `http://localhost`
  no se puede iniciar sesión.
- Sin volumen, la SQLite de `/app/instance` se pierde en cada reinicio.
- `run_flask.sh`: el aviso "Puerto ocupado" va a stdout y se cuela en `$(...)`,
  rompiendo el `-p` cuando 5003 está ocupado.
- `start.sh`: detecta puertos con `netstat -an | grep ":$port "`, que en macOS
  nunca coincide (netstat usa `.5003`).
- Los dos scripts duplican la misma lógica.

## Cambios

1. `run_flask.sh` como única implementación: `IMAGE` (por defecto
   `edefrutos/edefrutos-blog:latest`), `FLASK_ENV` (por defecto `development`),
   `SECRET_KEY` opcional, volumen `edefrutos-blog-data:/app/instance`, aviso de
   puerto a stderr, espera activa a `/health` (30 s) y log si falla.
2. `start.sh`: `exec run_flask.sh`.
3. `Flask Blog CMS.md`: árbol de ficheros, sección "Probar la imagen Docker en
   local" y nota sobre el puerto 5000 de AirPlay en macOS.

## Fuera de alcance

- `LEEME.md` describe TaskFlow (`edefrutos/flask-app`), no este blog: necesita
  reescritura o borrado aparte.
