---
type: quick
slug: scripts-arranque-imagen
status: complete
completed: 2026-12-06
---

# Resumen: scripts de arranque con la imagen del blog

- `run_flask.sh` reescrito según el plan; `start.sh` delega en él.
- Verificado en el sandbox con `docker build -t flask-blog .` e
  `IMAGE=flask-blog ./start.sh`: arranca en 5003, `/health` responde, volumen
  `edefrutos-blog-data` montado en `/app/instance`, `FLASK_ENV=development`,
  `/auth/login` 200.
- Detección de puerto: con un proceso escuchando en 5003, `find_available_port`
  devuelve `5004` y el aviso va a stderr.
- Limitación: en el sandbox `lsof` no ve los puertos publicados por el daemon
  Docker (otro espacio de red); en macOS con Docker Desktop sí aparecen.
- Pendiente: `LEEME.md` sigue documentando TaskFlow.
