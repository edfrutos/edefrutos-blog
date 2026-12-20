---
status: complete
---
# Resumen

- `.dockerignore`: `.env*` y `**/.env*` sustituyen a `.env` y `.env.example`. Construcción local verificada: ningún `.env*` en `/app`.
- `.gitignore`: `.env*` (con `!.env.example`) sustituye a la lista de ficheros concretos, que no cubría nombres nuevos como `.env.plesk-stack.yml`.
- `.env.production` (no versionado): `SECRET_KEY`, `JWT_SECRET_KEY`, `DESTINATION_SECRET_KEY` y `ADMIN_SEED_PASSWORD` regenerados.
- Pendiente del usuario: anular y sustituir la clave de Anthropic filtrada, borrar los tags `bb11830` y `latest` de Docker Hub (o hacer privado el repositorio), y volver a construir y publicar la imagen.
