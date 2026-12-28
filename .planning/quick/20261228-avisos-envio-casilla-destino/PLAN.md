---
slug: avisos-envio-casilla-destino
date: 2026-12-28
---

# Avisos de envíos desactualizados y casilla recordada por destino

1. Cada envío guarda la huella (SHA-256) de lo que salió: título, texto, resumen, etiquetas e imagen destacada. Si la
   entrada ya no coincide, aviso en el panel, en el editor y en la página de envío. No se usa `updated_at`: cambia al
   guardar sin tocar nada y al publicar. En envíos anteriores, sin huella, se compara la fecha y se dice «puede que».
2. «No repetir la imagen destacada» se recuerda por destino (marcada por defecto, como hasta ahora).
3. Migración `k51sendsync01`: `post_sends.content_hash` y `destinations.omit_repeated_image`. Versión 2.10.0.
