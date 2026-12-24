---
slug: no-repetir-destacada
date: 2026-12-24
---

# No repetir la imagen destacada en los envíos

Problema: en Redactor el tema muestra la destacada y la misma imagen abre el texto; se ve dos veces.

1. `payload.py`: variante del HTML sin la primera imagen, solo si es la destacada y no lleva enlace.
2. `WordPressClient.send_post`: usar esa variante solo si la destacada ha quedado asignada en el destino; si la
   subida falla se envía el texto completo, para no perder la imagen.
3. Casilla en la página de envío, marcada por defecto y visible solo cuando hay repetición. El blog no cambia.
