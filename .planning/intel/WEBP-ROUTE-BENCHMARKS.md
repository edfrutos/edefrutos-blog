# WebP Route Benchmarks — Baseline Reference

**Updated:** 2026-05-22  
**Phase:** 22 — Load benchmarks  
**Requirements:** TEST-11b

## Scope

Métricas **server-side** de latencia Flask (cliente Werkzeug) y tamaño HTML en rutas con entrega `<picture>` WebP. No incluye descarga de assets estáticos en navegador ni CDN.

## Environment (reference run)

| Parameter | Value |
|-----------|--------|
| Python | 3.11 |
| Database | SQLite `:memory:` (`TestingConfig`) |
| Seed post | `bench-webp-post` con `bench_feat.jpg` + `bench_feat.webp` |
| Tooling | pytest-benchmark 4.x, `--benchmark-min-rounds=5` |
| Host | macOS dev (Apple Silicon) |

## Route latency (median)

| Route | Median (µs) | Median (ms) | Mean (ms) | Notes |
|-------|-------------|-------------|-----------|-------|
| `GET /` (redirect) | 128.5 | 0.13 | 0.15 | 302 → `/blog` |
| `GET /blog` | 1,080.4 | 1.08 | 1.78 | Listado con `responsive_image` |
| `GET /post/bench-webp-post` | 1,383.7 | 1.38 | 1.62 | Detalle + featured + markdown |

> p50 = median de pytest-benchmark. CI smoke usa `--benchmark-min-rounds=2` (valores pueden variar ±30%).

## JPEG vs WebP delivery (HTML)

Post `bench-webp-post`, misma ruta, companion WebP presente vs renombrado temporalmente:

| Scenario | HTML bytes | `<source type="image/webp">` |
|----------|------------|------------------------------|
| Con companion WebP | 18,580 | Sí |
| Solo JPEG (`<img>`) | 18,495 | No |
| Δ markup | +85 (+0.5%) | — |

**Interpretación:** el markup `<picture>` añade ~85 bytes de HTML; el ahorro real de WebP ocurre en la **descarga del asset** (JPEG ~15–40 KB vs WebP ~10–25 KB según fase 17), no medido aquí.

## Reproduce locally

```bash
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest tests/benchmarks/ -m benchmark -q \
  --benchmark-min-rounds=5 \
  --benchmark-columns=min,max,mean,median
```

Comparativa entrega (assert en suite):

```bash
.venv/bin/pytest tests/benchmarks/test_route_latency.py::test_delivery_webp_vs_jpeg_only -m benchmark -v
```

## CI

Workflow [`.github/workflows/benchmarks.yml`](../../.github/workflows/benchmarks.yml) — smoke en push/PR a `main`, excluido del gate de cobertura en `tests.yml`.

## Related

- Seed: `tests/helpers/benchmark_seed.py`
- Suite: `tests/benchmarks/test_route_latency.py`
- WebP pipeline: fases 17–19 (v1.5)

---
*Intel baseline for TEST-11b*
