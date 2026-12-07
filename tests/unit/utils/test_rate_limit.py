"""Tests unitarios de rate_limit (sin HTTP)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from werkzeug.exceptions import TooManyRequests

import utils.rate_limit as rl


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    rl.clear_rate_limits()
    yield
    rl.clear_rate_limits()


def test_rate_limited_blocks_after_max_post_calls():
    @rl.rate_limited(max_calls=2, period=60)
    def handler():
        return 'ok'

    mock_request = MagicMock()
    mock_request.method = 'POST'
    mock_request.remote_addr = '203.0.113.1'

    with patch.object(rl, 'time') as mock_time, patch.object(rl, 'request', mock_request):
        mock_time.time.side_effect = [1000.0, 1001.0, 1002.0]
        assert handler() == 'ok'
        assert handler() == 'ok'
        with pytest.raises(TooManyRequests):
            handler()


def test_rate_limited_get_not_limited():
    @rl.rate_limited(max_calls=1, period=60)
    def handler():
        return 'ok'

    mock_request = MagicMock()
    mock_request.method = 'GET'
    mock_request.remote_addr = '203.0.113.1'

    with patch.object(rl, 'time') as mock_time, patch.object(rl, 'request', mock_request):
        mock_time.time.return_value = 1000.0
        for _ in range(5):
            assert handler() == 'ok'


def test_rate_limited_window_expires():
    @rl.rate_limited(max_calls=1, period=60)
    def handler():
        return 'ok'

    mock_request = MagicMock()
    mock_request.method = 'POST'
    mock_request.remote_addr = '203.0.113.2'

    with patch.object(rl, 'time') as mock_time, patch.object(rl, 'request', mock_request):
        mock_time.time.side_effect = [0.0, 61.0]
        assert handler() == 'ok'
        assert handler() == 'ok'


# ── Límites con ámbito y clave propia (GEN-05) ───────────────────────────────

def _post_request(ip: str = '203.0.113.1') -> MagicMock:
    mock_request = MagicMock()
    mock_request.method = 'POST'
    mock_request.remote_addr = ip
    return mock_request


def test_scoped_limit_uses_its_own_counter():
    @rl.rate_limited(max_calls=1, period=60)
    def contact():
        return 'ok'

    @rl.rate_limited(max_calls=1, period=60, scope='ai')
    def ai():
        return 'ok'

    with patch.object(rl, 'request', _post_request()):
        assert contact() == 'ok'
        assert ai() == 'ok'  # misma IP, contador distinto
        with pytest.raises(TooManyRequests):
            contact()
        with pytest.raises(TooManyRequests):
            ai()


def test_key_func_limits_per_user_not_per_ip():
    current = {'user': '1'}

    @rl.rate_limited(max_calls=1, period=60, scope='ai', key_func=lambda: current['user'])
    def ai():
        return 'ok'

    with patch.object(rl, 'request', _post_request()):
        assert ai() == 'ok'
        current['user'] = '2'
        assert ai() == 'ok'  # otro usuario detrás de la misma IP
        with pytest.raises(TooManyRequests):
            ai()


def test_callable_max_calls_evaluated_per_request():
    limit = {'value': 1}

    @rl.rate_limited(max_calls=lambda: limit['value'], period=60, scope='ai')
    def ai():
        return 'ok'

    with patch.object(rl, 'request', _post_request()):
        assert ai() == 'ok'
        limit['value'] = 2
        assert ai() == 'ok'
        with pytest.raises(TooManyRequests):
            ai()


def test_memory_backend_is_atomic_across_threads():
    import threading

    from utils.rate_limit_backend import MemoryRateLimitBackend

    backend = MemoryRateLimitBackend()
    allowed: list[bool] = []
    barrier = threading.Barrier(8)

    def worker() -> None:
        barrier.wait()
        for _ in range(50):
            allowed.append(backend.check_and_record('k', 100, 3600, 1000.0))

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert allowed.count(True) == 100
