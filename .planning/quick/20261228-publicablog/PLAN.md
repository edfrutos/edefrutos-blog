---
slug: publicablog
date: 2026-12-28
---

# La aplicación pasa a llamarse PublicaBlog

Lema: «Escribe una vez, publica en tu blog y envíalo a tus otros sitios.»

1. `APP_NAME` y `APP_TAGLINE` en la configuración; se ven en `/info`, en el pie (solo admin) y en los identificadores
   HTTP con los que la app se presenta a otras webs, que llevaban el apellido del autor.
2. Nombre y descripción por defecto del blog: los de PublicaBlog. La migración `l52publicablog01` guarda los
   anteriores en las instalaciones que ya tienen usuarios, para que su blog no cambie de nombre al actualizar.
3. Documentación; `Flask Blog CMS.md` pasa a `PublicaBlog.md`. Versión 2.11.0.

Fuera: repositorio, imagen de Docker Hub, contenedor y volumen de `run_flask.sh` (cambiar el volumen dejaría las
instalaciones locales como vacías).
