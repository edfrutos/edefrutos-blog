"""E2E: login admin con CSRF."""

import re

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.conftest import ADMIN_PASSWORD, ADMIN_USERNAME

pytestmark = pytest.mark.e2e


def test_admin_login_redirects_to_blog(page: Page) -> None:
    page.goto('/auth/login')
    page.locator('#username').fill(ADMIN_USERNAME)
    page.locator('#password').fill(ADMIN_PASSWORD)
    page.get_by_role('button', name='Entrar').click()
    expect(page).to_have_url(re.compile(r'/blog'))
    expect(page.get_by_role('link', name='Posts')).to_be_visible()
