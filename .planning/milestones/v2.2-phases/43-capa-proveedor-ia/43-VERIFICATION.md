---
phase: 43-capa-proveedor-ia
status: passed
verified: 2026-12-07
---

# Phase 43 — Verificación

## Criterios de éxito (ROADMAP)

| # | Criterio | Resultado | Evidencia |
|---|---|---|---|
| 1 | `AI_PROVIDER=none` o sin clave: la app arranca, tests verdes y `/health` lo refleja | ✅ | `TestingConfig` (`none`) → suite 275 passed; `test_health.py`: `ai.reason='disabled'`, `status` intacto, la clave nunca en el JSON; valores AI_* erróneos no lanzan (`test_ai_config.py`) |
| 2 | Toda la suite usa `FakeProvider`; humo real tras marcador opt-in | ✅ | `FakeProvider` + `MockTransport` (sin red); `anthropic_live` excluido en `addopts` y con skip sin clave (2 skipped); no está en ningún workflow |
| 3 | Pyright strict sin errores en `utils/ai/` | ✅ | `utils/ai` en `strict`; 0 errores en el proyecto completo con el SDK resuelto (comprobado con un error provocado) |

## Requisitos

| ID | Estado | Dónde |
|---|---|---|
| AI-01 | ✅ | `utils/ai/base.py`, `__init__.py`; ninguna vista/modelo importa `anthropic` |
| AI-02 | ✅ | `utils/ai/anthropic_provider.py`; salida estructurada sin `parse()` (43-RESEARCH §1.5) |
| AI-03 | ✅ (capa) | Config, desactivación y `/health`. Mostrar las acciones desactivadas con explicación en la UI corresponde a las fases 44/45, que crean esas acciones, usando `AIDisabledError.user_message` / `ai_status` |
| AI-04 | ✅ | `utils/ai/fake.py`; `TestingConfig` sin clave |
| AI-05 | ✅ | `utils/ai/call_log.py`; tests con `capture_logs()` verifican campos y ausencia de prompt, salida y clave |

## Entorno de producción

- Imagen `python:3.11-alpine` (aarch64) construida con el `Dockerfile` del repo: `anthropic` 2.17.0 y `pydantic` 2.14.4 se instalan; con clave ficticia `init_ai` registra `AnthropicProvider` y `/health` → `{'configured': True, 'provider': 'anthropic', 'model': 'claude-opus-5-5'}`.
- Los 73 tests de IA y `/health` pasan con Python 3.11.18 dentro de la imagen.

## Humo contra la API real

- 2026-12-07, en el Mac del usuario: `pytest -m anthropic_live tests/integration/test_ai_anthropic_live.py` → **2 passed in 2.93s** (stream de texto y salida estructurada con `claude-opus-5-5`).
- Antes, la instalación reveló que con clave y sin el paquete `anthropic` la app no arrancaba; corregido en `d206b16` (`reason='sdk_missing'`).
