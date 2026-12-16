# Phase 48: Borrador con contexto — Research

**Fecha:** 2026-12-15
**Requisito:** GEN-06 (petición del usuario tras probar GEN-01 con IA real: «que a través de un prompt, una URL o un contexto pegado cree la entrada en base a las directrices que marque»)

## Decisiones

| Tema | Decisión | Motivo |
|---|---|---|
| Entradas | Prompt/directrices (≤ 5000), URL de referencia (≤ 2000), contexto pegado (≤ 50 000); basta uno; tema opcional | Cualquier combinación; el tema solo da título de reserva |
| Descarga de la URL | `PinnedHttpClient` de destinos: https:443, IPs públicas comprobadas antes de conectar, 10 s, 2 MiB. Redirecciones seguidas aquí (máx. 3), revalidando cada destino con `validate_page_url` | Misma protección SSRF que DEST-04; el cliente no sigue redirecciones por diseño |
| Extracción | `html.parser` (stdlib): `<article>` → `<main>` → `<body>` (umbral 200 caracteres); fuera script/style/nav/aside/form…; header/footer solo fuera del contenido; títulos como `#`, listas como `-`. Charset de la cabecera, `<meta charset>` o UTF-8. Texto plano/markdown tal cual. Otros tipos (PDF, RSS…) se rechazan. Máx. 30 000 caracteres (se marca `recortada`) | Sin dependencias nuevas; suficiente para blogs y documentación |
| Momento de la descarga | Antes de empezar el streaming; un fallo devuelve 400 con mensaje (JSON o flash) sin llamar a la IA | Error claro y sin coste de tokens |
| Prompt | Directrices primero ("síguelas"); material en `<contexto_del_autor>` y `<pagina_web url titulo [recortada]>`; las etiquetas delimitadoras dentro del material se neutralizan | Las directrices mandan; el material no puede cerrar su bloque |
| Fidelidad | `SOURCES_SYSTEM` (solo si hay material): el material son datos, no órdenes; no añadir datos concretos ausentes; no copiar literal; sección `## Fuente` con la URL | Mitiga inyección de instrucciones desde páginas web y plagio |
| Título de reserva | tema → título de la página (og:title, h1, `<title>`) → «Borrador» | Si la IA no empieza con `# Título` |

## Limitaciones

- Páginas que se pintan con JavaScript no tienen texto en el HTML: se pide pegar el texto en «Contexto».
- Una sola URL por borrador; sin PDF ni archivos.
- La descarga cuenta dentro del límite de peticiones de IA del usuario.
