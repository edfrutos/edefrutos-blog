"""Tests unitarios de is_safe_redirect_target."""

from __future__ import annotations

from utils.url_safe import is_safe_redirect_target


def test_valid_internal_paths():
    assert is_safe_redirect_target('/blog') == '/blog'
    assert is_safe_redirect_target('/admin/post/new') == '/admin/post/new'
    assert is_safe_redirect_target('/contacto') == '/contacto'
    assert is_safe_redirect_target('  /admin  ') == '/admin'


def test_rejects_empty_and_none():
    assert is_safe_redirect_target(None) is None
    assert is_safe_redirect_target('') is None
    assert is_safe_redirect_target('   ') is None


def test_rejects_absolute_and_protocol_relative():
    assert is_safe_redirect_target('https://attacker.example/path') is None
    assert is_safe_redirect_target('http://localhost/admin') is None
    assert is_safe_redirect_target('//attacker.example/path') is None


def test_rejects_backslash_paths():
    assert is_safe_redirect_target('/\\attacker') is None
