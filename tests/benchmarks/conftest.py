"""Fixtures para suite de benchmarks HTTP (opt-in)."""

from __future__ import annotations

from collections.abc import Generator

import pytest

from app import create_app
from tests.helpers.benchmark_seed import (
    BENCH_SLUG,
    cleanup_benchmark_seed,
    seed_benchmark_post,
)


@pytest.fixture(scope='module')
def benchmark_app() -> Generator:
    """App Flask con post seed e imágenes bench_feat.* en uploads."""
    application = create_app('testing')
    seed_benchmark_post(application)
    yield application
    cleanup_benchmark_seed(application)


@pytest.fixture(scope='module')
def benchmark_client(benchmark_app):
    return benchmark_app.test_client()


@pytest.fixture(scope='module')
def bench_slug() -> str:
    return BENCH_SLUG
