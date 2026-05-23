"""Benchmarks de latencia HTTP en rutas con entrega WebP (TEST-11)."""

from __future__ import annotations

import os

import pytest

from tests.helpers.benchmark_seed import BENCH_JPEG, BENCH_WEBP

pytestmark = pytest.mark.benchmark


@pytest.mark.benchmark(group='routes')
def test_bench_index_redirect(benchmark, benchmark_client):
    response = benchmark(benchmark_client.get, '/')
    assert response.status_code in (301, 302)


@pytest.mark.benchmark(group='routes')
def test_bench_blog_list(benchmark, benchmark_client):
    response = benchmark(benchmark_client.get, '/blog')
    assert response.status_code == 200


@pytest.mark.benchmark(group='routes')
def test_bench_post_detail(benchmark, benchmark_client, bench_slug):
    response = benchmark(benchmark_client.get, f'/post/{bench_slug}')
    assert response.status_code == 200


@pytest.mark.benchmark(group='delivery')
def test_delivery_webp_vs_jpeg_only(benchmark_client, bench_slug, benchmark_app):
    """Compara markup y tamaño HTML con companion WebP vs solo JPEG."""
    path = f'/post/{bench_slug}'
    upload_folder = str(benchmark_app.config['UPLOAD_FOLDER'])
    jpeg_path = os.path.join(upload_folder, BENCH_JPEG)
    webp_path = os.path.join(upload_folder, BENCH_WEBP)
    webp_backup = f'{webp_path}.bench_bak'

    with_webp = benchmark_client.get(path)
    assert with_webp.status_code == 200
    html_with = with_webp.data.decode()
    size_with_webp = len(html_with)
    assert 'image/webp' in html_with
    assert BENCH_WEBP in html_with

    os.rename(webp_path, webp_backup)
    try:
        without_webp = benchmark_client.get(path)
        assert without_webp.status_code == 200
        html_without = without_webp.data.decode()
        size_jpeg_only = len(html_without)
        assert 'image/webp' not in html_without
        assert BENCH_JPEG in html_without
    finally:
        os.rename(webp_backup, webp_path)

    assert size_with_webp >= size_jpeg_only
