# Phase 22 Summary — Load Benchmarks

**Plan:** 22-01-PLAN.md  
**Completed:** 2026-05-22  
**Requirements:** TEST-11 ✓, TEST-11b ✓

## Delivered

| Artifact | Purpose |
|----------|---------|
| `pytest-benchmark>=4.0.0` | Medición latencia HTTP |
| `pytest.ini` marker `benchmark` | Opt-in; excluido del run default |
| `tests/helpers/benchmark_seed.py` | Post `bench-webp-post` + imágenes sintéticas |
| `tests/benchmarks/` | 3 benchmarks rutas + comparativa entrega |
| `.planning/intel/WEBP-ROUTE-BENCHMARKS.md` | Baseline median + HTML JPEG vs WebP |
| `.github/workflows/benchmarks.yml` | CI smoke `--benchmark-min-rounds=2` |
| `README.md` | Subsección benchmarks opt-in |

## Verification

| Check | Result |
|-------|--------|
| `pytest tests/` (default) | 86 passed, 7 deselected |
| `pytest tests/benchmarks/ -m benchmark` | 4 passed |
| `pyright` | 0 errors |

## Baseline highlights (reference run)

- `/` median ~0.13 ms; `/blog` ~1.08 ms; `/post/bench-webp-post` ~1.38 ms
- HTML con `<picture>` WebP: +85 bytes vs solo JPEG (markup); ahorro de asset no medido server-side

---
*Phase 22 complete*
