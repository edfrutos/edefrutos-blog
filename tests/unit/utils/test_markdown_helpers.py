"""Tests unitarios de markdown_helpers."""

from __future__ import annotations

import pytest

from utils.markdown_helpers import extract_first_markdown_image_url


@pytest.mark.parametrize(
    'content,expected',
    [
        (None, None),
        ('', None),
        ('   ', None),
        ('Texto sin imagen', None),
        ('![alt](https://cdn.example/img.jpg)', 'https://cdn.example/img.jpg'),
        ('## T\n\n![x](sample.jpg){.center}', 'sample.jpg'),
        ('![alt]()', None),
    ],
)
def test_extract_first_markdown_image_url(content, expected):
    assert extract_first_markdown_image_url(content) == expected
