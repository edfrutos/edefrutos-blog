"""Tests unitarios de rate_limit (sin HTTP)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from werkzeug.exceptions import TooManyRequests

import utils.rate_limit as rl


@pytest.fixture(autouse=True)
def _clear_rate_limit_storage():
    rl._rate_limit_storage.clear()
    yield
    rl._rate_limit_storage.clear()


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
