---
slug: renombrar-repo-imagen
date: 2026-12-29
---

# Repositorio e imagen pasan a llamarse publicablog

1. Repositorio renombrado por el usuario en GitHub (la dirección antigua redirige): enlaces y remoto actualizados.
2. Imagen: `edefrutos/publicablog`, copiada con `docker buildx imagetools create` desde `edefrutos/edefrutos-blog:8642151`,
   sin recompilar. Debe existir antes de fusionar, porque `run_flask.sh` la descarga por defecto.
3. No cambian el contenedor ni el volumen de `run_flask.sh`, ni los datos del servidor. La imagen antigua se conserva.
