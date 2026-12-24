---
status: complete
date: 2026-12-24
---

# Resumen

- Casilla «No repetir la imagen destacada en el texto» en la página de envío, marcada por defecto. Solo aparece
  si la primera imagen del texto es la destacada, está en el blog y no lleva enlace.
- La imagen se quita del HTML enviado solo si la destacada ha quedado asignada en el destino; si falla la subida,
  el texto va completo. El blog no cambia.
- La elección no se guarda por destino: hay que desmarcarla en cada envío a un sitio que no muestre la destacada.
- Versión 2.8.0, sin migraciones ni variables nuevas.

## Comprobado
- 659 pruebas unitarias y de integración (WordPress simulado) y Pyright. Sin prueba contra un WordPress real.
