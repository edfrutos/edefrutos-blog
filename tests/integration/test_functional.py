"""Batería funcional E2E — paridad con test_functional.py (31 checks)."""

from __future__ import annotations

import io
import json
import os

from PIL import Image

from tests.conftest import AVATARS_DIR


class TestFunctionalBattery:
    """Orden de métodos = orden de ejecución (sesión compartida vía logged_in_client)."""

    def test_01_session_after_login(self, logged_in_client):
        """Login vía fixture logged_in_client (POST → 302); sesión activa en admin."""
        r = logged_in_client.get('/admin/')
        assert r.status_code == 200, f'Login admin → sesión: {r.status_code}'

    def test_02_public_pages(self, logged_in_client):
        for path in ['/blog', '/health', '/metrics', '/info', '/api/status', '/api/posts']:
            r = logged_in_client.get(path)
            assert r.status_code == 200, f'GET {path}: {r.status_code}'

    def test_03_health_email_block(self, logged_in_client):
        r = logged_in_client.get('/health')
        health = json.loads(r.data)
        assert 'email' in health and 'configured' in health['email'], (
            f'GET /health incluye email.configured: {health.get("email", {})}'
        )
        r = logged_in_client.get('/health/email')
        assert r.status_code in (200, 503), f'GET /health/email: {r.status_code}'

    def test_04_auth_routes_redirect_when_logged_in(self, logged_in_client):
        for path in ['/auth/login', '/auth/register', '/auth/forgot-password']:
            r = logged_in_client.get(path)
            assert r.status_code == 302, f'GET {path} (autenticado → 302): {r.status_code}'

    def test_05_admin_pages(self, logged_in_client):
        for path in [
            '/admin/',
            '/admin/users',
            '/admin/users/1/edit',
            '/admin/export',
            '/admin/post/new',
            '/auth/profile',
        ]:
            r = logged_in_client.get(path)
            assert r.status_code == 200, f'GET {path} (autenticado): {r.status_code}'

    def test_06_create_and_publish_post(self, logged_in_client):
        r = logged_in_client.post(
            '/admin/post/new',
            data={
                'title': 'Post de verificación funcional',
                'content': (
                    '## Hola\n\nEste es un **post de prueba** con `código`.\n\n'
                    '![img](sample.jpg){.center}'
                ),
                'summary': 'Resumen demo',
                'tags': 'demo, funcional',
                'action': 'publish',
            },
            follow_redirects=True,
        )
        assert r.status_code == 200, f'POST /admin/post/new (publicar): {r.status_code}'

    def test_07_api_posts_and_detail(self, logged_in_client):
        r = logged_in_client.get('/api/posts')
        data = json.loads(r.data)
        count = len(data.get('posts', []))
        assert count >= 1, f'GET /api/posts (tiene posts): {count} posts'
        slug = data['posts'][0]['slug']
        r = logged_in_client.get(f'/post/{slug}')
        assert r.status_code == 200, f'GET /post/{slug[:28]}: {r.status_code}'

    def test_08_upload_editor_image(self, logged_in_client):
        img = Image.new('RGB', (200, 150), color=(102, 126, 234))
        buf = io.BytesIO()
        img.save(buf, 'JPEG')
        buf.seek(0)
        r = logged_in_client.post(
            '/admin/upload-image',
            data={'image': (buf, 'sample.jpg')},
            content_type='multipart/form-data',
        )
        resp = json.loads(r.data)
        assert 'filePath' in resp.get('data', {}), (
            f'POST /admin/upload-image: {resp.get("data", {}).get("filePath", resp)}'
        )

    def test_09_upload_and_delete_avatar(self, logged_in_client):
        img2 = Image.new('RGB', (300, 300), color=(16, 185, 129))
        buf2 = io.BytesIO()
        img2.save(buf2, 'JPEG')
        buf2.seek(0)
        r = logged_in_client.post(
            '/auth/profile',
            data={
                'email': 'admin@example.com',
                'first_name': 'Admin',
                'last_name': 'Test',
                'avatar': (buf2, 'avatar.jpg'),
            },
            content_type='multipart/form-data',
            follow_redirects=True,
        )
        assert r.status_code == 200, f'POST /auth/profile (subir avatar): {r.status_code}'

        avatars = [f for f in os.listdir(AVATARS_DIR) if f != '.gitkeep']
        assert len(avatars) > 0, f'Avatar guardado en disco: {avatars or "NINGUNO"}'

        logged_in_client.post('/auth/profile/delete-avatar', follow_redirects=True)
        avatars_after = [f for f in os.listdir(AVATARS_DIR) if f != '.gitkeep']
        assert len(avatars_after) == 0, (
            f'DELETE avatar (vuelve a inicial): quedan {avatars_after}'
        )

    def test_10_invalid_image_upload(self, logged_in_client):
        r = logged_in_client.post(
            '/admin/upload-image',
            data={'image': (io.BytesIO(b'no soy imagen'), 'fake.jpg')},
            content_type='multipart/form-data',
        )
        resp = json.loads(r.data)
        assert r.status_code == 400, f'Upload imagen inválida → 400: {resp.get("error", "")}'

    def test_11_http_errors(self, logged_in_client):
        r = logged_in_client.get('/ruta-inexistente')
        assert r.status_code == 404, f'GET /ruta-inexistente → 404: {r.status_code}'
        r = logged_in_client.get('/api/posts/slug-no-existe')
        assert r.status_code == 404, f'GET /api/posts/slug-no-existe → 404: {r.status_code}'

    def test_12_logout_and_protection(self, logged_in_client):
        r = logged_in_client.get('/auth/logout', follow_redirects=True)
        assert r.status_code == 200, f'GET /auth/logout: {r.status_code}'
        r = logged_in_client.get('/admin/')
        assert r.status_code == 302, f'GET /admin/ post-logout → 302: {r.status_code}'
        r = logged_in_client.get('/auth/profile')
        assert r.status_code == 302, f'GET /auth/profile post-logout → 302: {r.status_code}'
