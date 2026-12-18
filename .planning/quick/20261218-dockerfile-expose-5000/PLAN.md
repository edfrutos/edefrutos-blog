---
type: quick
slug: dockerfile-expose-5000
created: 2026-12-18
origin: despliegue real de v2.2 (sección 7 de .planning/v2.2-UAT.md)
---

# Quick: EXPOSE coincide con el puerto de Gunicorn

`Dockerfile` declaraba `EXPOSE 5003`, pero Gunicorn escucha en 5000 (`--bind 0.0.0.0:5000`, `HEALTHCHECK` y `run_flask.sh -p PUERTO:5000`). La extensión Docker de Plesk propone el mapeo de puertos a partir de `EXPOSE`, así que ofrecía 5003, un puerto donde no escucha nadie. Cambio: `EXPOSE 5000`.
