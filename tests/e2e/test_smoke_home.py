"""Smoke E2E: home redirige al listado del blog."""

import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_home_redirects_to_blog_brand_visible(page: Page) -> None:
    page.goto('/')
    expect(page).to_have_url(re.compile(r'/blog'))
    brand = page.locator('a.brand')
    expect(brand).to_be_visible()
    expect(brand).to_contain_text('EdeFrutos Blog')
