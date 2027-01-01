# Product

## Register

product

## Users

**Primary:** Autor y administrador del blog. Eres quien escribe en Markdown, sube imágenes, invita usuarios, envía entradas a otros sitios WordPress y mantiene el despliegue. Usas el panel admin con frecuencia; el blog público es la vitrina de tu trabajo, no el centro de tu flujo diario.

**Secondary:** Lectores que llegan desde buscadores o redes sociales para leer posts. Contexto: móvil o desktop, sesiones cortas, alta tolerancia a abandonar si la lectura no es clara.

**Register override:** Superficies públicas del blog (listado, detalle de post) se tratan como **brand** en tareas de diseño: tipografía, ritmo editorial, identidad al compartir. Panel admin, auth y formularios se tratan como **product**: herramienta eficiente, predecible, sin decoración superflua.

## Product Purpose

Blog personal con CMS integrado donde el contenido (Markdown) es lo que importa y el código debe inspirar confianza. Existe para publicar escritos técnicos o personales con un stack mantenible (Flask, type safety, tests) y un admin que no estorbe al escribir. El éxito se mide en: publicar sin fricción, que el sitio se vea serio al compartirlo, y que cada mejora de UI respete la calidad del backend.

## Brand Personality

**Tres palabras:** claro, fiable, sin ruido.

**Voz:** Preciso y sobrio. Competente sin presumir. Copy directo, sin marketing vacío. El tono de documentación bien escrita: respeta el tiempo del lector y del autor.

**Emociones objetivo:** Confianza técnica al visitar; calma y control al administrar.

## Anti-references

- **SaaS genérico:** gradientes púrpura/azul decorativos, grids de cards idénticas (icono + título + texto), hero metrics, glassmorphism, side-stripe borders en alertas, modal como primera opción.
- **Startup template:** navbar sticky con pill buttons genéricos, paleta Tailwind default sin intención, sensación "AI slop" o dashboard de producto que no existe.
- **Espectáculo sobre contenido:** animaciones gratuitas, tipografía display en cuerpo, chrome visual que compite con el Markdown.

**Nota:** El CSS actual en `base.html` incluye señales a corregir (gradiente nav, flash con border-left de acento). Futuras iteraciones Impeccable deben alejarse de estos patrones.

## Design Principles

1. **Confianza antes que espectáculo:** La interfaz demuestra cuidado técnico; no necesita parecer "startup" para ser creíble.
2. **Dos registros, una voz:** Blog público con ritmo editorial; admin como herramienta densa y legible. Misma sobriedad en ambos.
3. **Practice what you preach:** La UI refleja el estándar del código (type-safe, testeado, predecible). Sin atajos visuales que contradigan ese mensaje.
4. **Contenido primero:** En lectura, tipografía y espaciado sirven al Markdown. En admin, densidad útil sin ornamentación.
5. **Accesible por defecto:** WCAG 2.2 AA no es fase opcional; contraste, foco y reduced motion son requisitos de ship.

## Accessibility & Inclusion

- **Objetivo:** WCAG 2.2 nivel AA.
- **Contraste:** Texto y controles interactivos cumplen ratios AA en temas claro (default actual).
- **Teclado:** Navegación completa en admin, auth y formularios; foco visible en todos los controles.
- **Motion:** Respetar `prefers-reduced-motion`; no animar propiedades de layout.
- **Idioma:** Interfaz en español; `lang="es"` en documento raíz.
- **Imágenes:** Alt text en featured images y uploads; OG images con texto mínimo (fase v1.7).
