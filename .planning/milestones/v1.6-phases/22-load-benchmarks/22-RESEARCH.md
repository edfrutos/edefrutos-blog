# Phase 22 Research: Load Benchmarks

**Researched:** 2026-05-22
**Phase:** 22 — Load benchmarks
**Requirements:** TEST-11, TEST-11b

## Current State

| Component | Estado |
|-----------|--------|
| WebP pipeline | Activo (fases 17–19): upload dual, `<picture>`, `webp_url_for_jpeg` |
| pytest-benchmark | **No** en `requirements.txt` |
| Benchmarks existentes | Ninguno en repo |
| CI default | `tests.yml` — pytest + cov 70%; sin benchmarks |
| Rutas objetivo | `/` → redirect `/blog`; `/blog` (listado + `responsive_image`); `/post/<slug>` (markdown + featured) |

## Goal

Métricas reproducibles de latencia HTTP en rutas con imágenes, más documento intel con comparativa entrega JPEG vs WebP (`<picture>`), sin alargar CI por defecto.

## Recommended Approach

### 1. pytest-benchmark

Añadir `pytest-benchmark>=4.0` a `requirements.txt` (sección Testing).

Ventajas: integración pytest, stats mean/median/IQR, export JSON (`--benchmark-json`), marker nativo `@pytest.mark.benchmark`.

### 2. Marker `benchmark` (opt-in)

```ini
benchmark: HTTP route latency suite (slow, opt-in)
addopts = -ra -m "not e2e and not postgresql and not benchmark"
```

Mismo patrón que fases 21 (postgresql) y 10–12 (e2e).

### 3. Suite `tests/benchmarks/`

| Archivo | Rol |
|---------|-----|
| `conftest.py` | `benchmark_app`, `benchmark_client`, seed post + imágenes |
| `test_route_latency.py` | `@pytest.mark.benchmark` en `/`, `/blog`, `/post/<slug>` |

**Seed:** post publicado con `featured_image_url='/static/uploads/bench_feat.jpg'`, ficheros `bench_feat.jpg` + `bench_feat.webp` en `static/uploads/` (Pillow synthetic ~800×600).

**Warmup:** pytest-benchmark warmup on; min_rounds=5 local, 3 en CI smoke.

### 4. Comparativa JPEG vs WebP (TEST-11b)

En `test_route_latency.py` o helper dedicado:

- Medir `len(response.data)` y presencia de `<source type="image/webp"` con companion
- Segunda medición: renombrar/mover `.webp` temporalmente → solo `<img>` JPEG
- Documentar deltas en `.planning/intel/WEBP-ROUTE-BENCHMARKS.md` (tabla referencia + metodología)

No bloquear CI con umbrales estrictos de latencia (hardware variable); smoke = benchmarks ejecutan sin error.

### 5. CI job opcional

`.github/workflows/benchmarks.yml`:

- Trigger: `workflow_dispatch` + `push`/`pull_request` a `main` (job rápido smoke, ~1 min)
- `pytest tests/benchmarks/ -m benchmark -q --benchmark-min-rounds=2 --benchmark-warn=default`
- Sin `--benchmark-compare-fail` (no regression gate en CI default)

Alternativa considerada: solo `workflow_dispatch` — descartada; ROADMAP pide “localmente y en CI”.

### 6. Intel doc

`.planning/intel/WEBP-ROUTE-BENCHMARKS.md`:

- Fecha, entorno (Python 3.11, SQLite :memory:)
- Tabla: ruta | median ms (webp) | median ms (jpeg-only) | HTML bytes Δ
- Nota: latencia server-side Flask; no mide descarga de assets estáticos en browser
- Comando repro: `pytest -m benchmark --benchmark-columns=min,max,mean,median`

## Pitfalls

| Riesgo | Mitigación |
|--------|------------|
| `increment_views` en post_detail muta BD | Seed slug dedicado; benchmark reutiliza mismo post (views drift aceptable) o mock |
| CI más lento | Marker excluido de addopts; job separado |
| Números obsoletos en intel | Fecha + “reference run”; re-generar con `--benchmark-json` |
| git-secrets en planning | Evitar credenciales en ejemplos |

## Out of Scope

- Benchmark de descarga `/static/uploads/*.webp` (CDN/nginx)
- pytest-benchmark en gate de `tests.yml` cov
- Comparativa AVIF (fase 23)

---
*Phase 22 research complete*
