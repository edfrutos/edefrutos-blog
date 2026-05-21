"""Tests unitarios del backend Redis (fakeredis, sin servidor real)."""

from __future__ import annotations

import fakeredis
from fakeredis import FakeServer

from utils.rate_limit_backend import RedisRateLimitBackend


def test_redis_backend_blocks_after_max():
    backend = RedisRateLimitBackend(fakeredis.FakeRedis())
    key = '203.0.113.1'
    assert backend.check_and_record(key, max_calls=2, period=60, now=1000.0) is True
    assert backend.check_and_record(key, max_calls=2, period=60, now=1001.0) is True
    assert backend.check_and_record(key, max_calls=2, period=60, now=1002.0) is False


def test_redis_backend_shared_across_instances():
    server = FakeServer()
    backend_a = RedisRateLimitBackend(fakeredis.FakeRedis(server=server))
    backend_b = RedisRateLimitBackend(fakeredis.FakeRedis(server=server))
    key = '203.0.113.99'

    assert backend_a.check_and_record(key, max_calls=2, period=60, now=1000.0) is True
    assert backend_a.check_and_record(key, max_calls=2, period=60, now=1001.0) is True
    assert backend_b.check_and_record(key, max_calls=2, period=60, now=1002.0) is False


def test_redis_sliding_window_expires():
    backend = RedisRateLimitBackend(fakeredis.FakeRedis())
    key = '203.0.113.2'

    assert backend.check_and_record(key, max_calls=1, period=60, now=0.0) is True
    assert backend.check_and_record(key, max_calls=1, period=60, now=1.0) is False
    assert backend.check_and_record(key, max_calls=1, period=60, now=61.0) is True
