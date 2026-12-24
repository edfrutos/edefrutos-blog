---
slug: imagen-destacada-y-fechas
date: 2026-12-24
---

# Fechas en español e imagen destacada en los envíos

Petición: los meses salen en inglés en el blog y la imagen destacada no viaja al enviar a WordPress.

1. `utils/date_helpers.py` y filtros Jinja: fecha larga, corta y mes con año, sin depender del locale del
   sistema. Usarlos en entrada, listado y perfil. El RFC 2822 de `utils/wxr.py` sigue en inglés.
2. `utils/destinations/featured_image.py`: carga la imagen destacada solo si es un fichero de imagen dentro de
   `static/`; las externas se avisan, no se descargan.
3. `WordPressClient`: subir a la biblioteca de medios y asignar `featured_media`. El slug del medio sale del
   contenido (SHA-256), así que al reenviar se reutiliza sin migración ni duplicados.
4. Un fallo con la imagen es un aviso, nunca impide el envío; sin imagen no se toca la del destino.
