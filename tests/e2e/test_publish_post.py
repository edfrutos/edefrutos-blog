"""E2E: admin publica un post y aparece en el listado público."""

import re
import uuid

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_admin_publishes_post_visible_on_blog(logged_in_page: Page) -> None:
    title = f'E2E-{uuid.uuid4().hex[:8]}'
    logged_in_page.goto('/admin/post/new')
    expect(logged_in_page.locator('.CodeMirror')).to_be_visible(timeout=15000)
    logged_in_page.locator('#title').fill(title)
    body = f'# {title}\n\nContenido E2E automatizado.'
    cm = logged_in_page.locator('.CodeMirror textarea')
    if cm.count() > 0:
        cm.first.fill(body)
    else:
        logged_in_page.locator('#content').fill(body, force=True)
    logged_in_page.locator('button[name="action"][value="publish"]').click()
    expect(logged_in_page).to_have_url(re.compile(r'/admin'))
    logged_in_page.goto('/blog')
    expect(logged_in_page.get_by_role('link', name=title)).to_be_visible()
