# BLACKBOX.md — Contexto para asistentes de IA

Punto de entrada breve. El detalle está en los documentos enlazados, para no mantenerlo dos veces.

**PublicaBlog** es un blog con panel propio hecho con Flask: entradas en Markdown, envío a sitios WordPress e IA opcional.

| Para saber… | Lee |
|---|---|
| Funciones, rutas, variables y estructura | [PublicaBlog.md](PublicaBlog.md) |
| Puesta en marcha rápida | [LEEME.md](LEEME.md) |
| Despliegue y vuelta atrás entre versiones | [DEPLOY.md](DEPLOY.md) |
| Convenciones de código y flujo de trabajo | [CLAUDE.md](CLAUDE.md) |
| Producto y diseño | [PRODUCT.md](PRODUCT.md) y [DESIGN.md](DESIGN.md) |
| Estado actual y decisiones | [.planning/STATE.md](.planning/STATE.md) y [.planning/PROJECT.md](.planning/PROJECT.md) |

## Lo imprescindible

- Interfaz, docstrings y documentación en español; nombres del código en inglés.
- Python 3.11+, Pyright en modo strict y pruebas con `pytest`; ambas comprobaciones se ejecutan en cada PR.
- Los cambios de modelos llevan migración de Alembic (`flask db migrate`).
- Las rutas `/api/*` responden los errores en JSON; el resto, en HTML.
- Ningún secreto en el repositorio, los logs ni las respuestas. Las variables se documentan en `.env.example`.
- Lo que llega a `main` dentro de `landing/` se publica solo en `publicablog.com`.
