---
status: planned
---
# Excluir todos los ficheros .env* de la imagen Docker

La imagen publicada `edefrutos/edefrutos-blog:bb11830`/`latest` (repositorio público) contenía `/app/.env.production` con los secretos de producción: `.dockerignore` excluía `.env` pero no `.env.production`.

- Cambiar las entradas `.env` / `.env.example` de `.dockerignore` por `.env*` y `**/.env*`.
- Verificar con una construcción local que `/app` no contiene ningún `.env*`.
- Fuera del repo: regenerar los secretos propios de `.env.production`; el usuario anula la clave de Anthropic y borra los tags filtrados de Docker Hub.
