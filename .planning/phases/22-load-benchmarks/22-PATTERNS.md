# Phase 22 Patterns

**Phase:** 22 — Load benchmarks
**Mapped:** 2026-05-22

## Pattern Assignments

| File | Role | Analog | Notes |
|------|------|--------|-------|
| `tests/benchmarks/conftest.py` | Fixtures seed + client | `tests/conftest.py` | Module scope |
| `tests/benchmarks/test_route_latency.py` | Latency benchmarks | `tests/integration/test_health.py` | `@pytest.mark.benchmark` |
| `tests/helpers/benchmark_seed.py` | Post + upload files | `tests/integration/test_functional.py` post create | Synthetic JPEG/WebP |
| `pytest.ini` | Marker benchmark | `postgresql`, `e2e` | Excluir default |
| `requirements.txt` | pytest-benchmark | pytest-cov block | `>=4.0` |
| `.github/workflows/benchmarks.yml` | CI smoke | `postgresql.yml` | Job paralelo |
| `.planning/intel/WEBP-ROUTE-BENCHMARKS.md` | Baseline doc | `PYRIGHT-ROLLOUT.md` | TEST-11b |

## Reference: opt-in marker (phase 21)

```ini
markers =
    benchmark: HTTP route latency suite (slow, opt-in)
addopts = -ra -m "not e2e and not postgresql and not benchmark"
```

## Reference: pytest-benchmark example

```python
@pytest.mark.benchmark(group="routes")
def test_bench_blog_list(benchmark, benchmark_client):
    result = benchmark(benchmark_client.get, "/blog")
    assert result.status_code == 200
```

## Reference: seed helper

```python
BENCH_SLUG = "bench-webp-post"
BENCH_JPEG = "bench_feat.jpg"
BENCH_WEBP = "bench_feat.webp"

def seed_benchmark_post(app, uploads_dir: str) -> str:
    """Crea post publicado + par jpg/webp; retorna slug."""
    ...
```

## Reference: CI workflow (smoke)

```yaml
- run: pytest tests/benchmarks/ -m benchmark -q --benchmark-min-rounds=2
```

## JPEG vs WebP comparison pattern

```python
def _html_bytes(client, path: str) -> int:
    return len(client.get(path).data)

# Con companion → picture + webp source
# Sin companion (webp renombrado) → img jpeg only
```

---
*Pattern mapping complete*
