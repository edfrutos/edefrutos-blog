"""
Batería de tests funcionales — edefrutos-blog
Ejecutar con: .venv/bin/python test_functional.py
"""
import sys, os, io, json
os.chdir('/Users/edefrutos/edefrutos-blog')

from app import create_app
from PIL import Image

app = create_app('development')  # development: sin SESSION_COOKIE_SECURE
app.config['TESTING'] = True
app.config['WTF_CSRF_ENABLED'] = False
results = []

def check(label, condition, detail=''):
    icon = '✅' if condition else '❌'
    print(f"{icon} {label:<45} {detail}")
    results.append(condition)

with app.test_client() as c:

    # ── 0. Cleanup avatars de tests anteriores ─────────────────────────────
    avatars_dir = 'static/uploads/avatars'
    if os.path.exists(avatars_dir):
        for f in os.listdir(avatars_dir):
            if f != '.gitkeep':
                os.remove(os.path.join(avatars_dir, f))

    # ── 1. Login (sin follow_redirects para que la cookie se establezca) ───
    r = c.post('/auth/login', data={'username':'admin','password':'34Maf15si'})
    check("Login admin → 302", r.status_code == 302, str(r.status_code))

    # ── 2. Páginas públicas ─────────────────────────────────────────────────
    # Nota: /auth/login, /register y /forgot-password redirigen (302) si ya hay sesión activa
    for path in ['/blog', '/health', '/metrics', '/info', '/api/status', '/api/posts']:
        r = c.get(path)
        check(f"GET {path}", r.status_code == 200, str(r.status_code))

    r = c.get('/health')
    health = json.loads(r.data)
    check(
        "GET /health incluye email.configured",
        'email' in health and 'configured' in health['email'],
        str(health.get('email', {})),
    )
    r = c.get('/health/email')
    check("GET /health/email", r.status_code in (200, 503), str(r.status_code))
    for path in ['/auth/login', '/auth/register', '/auth/forgot-password']:
        r = c.get(path)
        check(f"GET {path} (autenticado → 302)", r.status_code == 302, str(r.status_code))

    # ── 3. Panel admin con sesión ───────────────────────────────────────────
    for path in ['/admin/', '/admin/users', '/admin/users/1/edit',
                 '/admin/export', '/admin/post/new', '/auth/profile']:
        r = c.get(path)
        check(f"GET {path} (autenticado)", r.status_code == 200, str(r.status_code))

    # ── 4. Crear y publicar post ────────────────────────────────────────────
    r = c.post('/admin/post/new', data={
        'title': 'Post de verificación funcional',
        'content': '## Hola\n\nEste es un **post de prueba** con `código`.\n\n![img](sample.jpg){.center}',
        'summary': 'Resumen demo',
        'tags': 'demo, funcional',
        'action': 'publish'
    }, follow_redirects=True)
    check("POST /admin/post/new (publicar)", r.status_code == 200, str(r.status_code))

    # ── 5. API posts ────────────────────────────────────────────────────────
    r = c.get('/api/posts')
    data = json.loads(r.data)
    count = len(data.get('posts', []))
    check("GET /api/posts (tiene posts)", count >= 1, f"{count} posts")

    # ── 6. Post detail ──────────────────────────────────────────────────────
    if count >= 1:
        slug = data['posts'][0]['slug']
        r = c.get(f'/post/{slug}')
        check(f"GET /post/{slug[:28]}", r.status_code == 200, str(r.status_code))

    # ── 7. Upload imagen editor ─────────────────────────────────────────────
    img = Image.new('RGB', (200, 150), color=(102, 126, 234))
    buf = io.BytesIO()
    img.save(buf, 'JPEG')
    buf.seek(0)
    r = c.post('/admin/upload-image',
               data={'image': (buf, 'sample.jpg')},
               content_type='multipart/form-data')
    resp = json.loads(r.data)
    ok = 'filePath' in resp.get('data', {})
    check("POST /admin/upload-image", ok, resp.get('data', {}).get('filePath', str(resp)))

    # ── 8. Upload avatar ────────────────────────────────────────────────────
    img2 = Image.new('RGB', (300, 300), color=(16, 185, 129))
    buf2 = io.BytesIO()
    img2.save(buf2, 'JPEG')
    buf2.seek(0)
    r = c.post('/auth/profile', data={
        'email': 'admin@example.com',
        'first_name': 'Admin',
        'last_name': 'Test',
        'avatar': (buf2, 'avatar.jpg')
    }, content_type='multipart/form-data', follow_redirects=True)
    check("POST /auth/profile (subir avatar)", r.status_code == 200, str(r.status_code))

    avatars = [f for f in os.listdir('static/uploads/avatars') if f != '.gitkeep']
    check("Avatar guardado en disco", len(avatars) > 0, avatars[0] if avatars else 'NINGUNO')

    # ── 9. Eliminar avatar ──────────────────────────────────────────────────
    r = c.post('/auth/profile/delete-avatar', follow_redirects=True)
    avatars_after = [f for f in os.listdir('static/uploads/avatars') if f != '.gitkeep']
    check("DELETE avatar (vuelve a inicial)", len(avatars_after) == 0,
          'OK' if not avatars_after else f"Quedan: {avatars_after}")

    # ── 10. Validación imagen inválida ──────────────────────────────────────
    r = c.post('/admin/upload-image',
               data={'image': (io.BytesIO(b'no soy imagen'), 'fake.jpg')},
               content_type='multipart/form-data')
    resp = json.loads(r.data)
    check("Upload imagen inválida → 400", r.status_code == 400, resp.get('error', ''))

    # ── 11. Errores HTTP ────────────────────────────────────────────────────
    r = c.get('/ruta-inexistente')
    check("GET /ruta-inexistente → 404", r.status_code == 404, str(r.status_code))
    r = c.get('/api/posts/slug-no-existe')
    check("GET /api/posts/slug-no-existe → 404", r.status_code == 404, str(r.status_code))

    # ── 12. Logout y protección ─────────────────────────────────────────────
    r = c.get('/auth/logout', follow_redirects=True)
    check("GET /auth/logout", r.status_code == 200, str(r.status_code))
    r = c.get('/admin/')
    check("GET /admin/ post-logout → 302", r.status_code == 302, str(r.status_code))
    r = c.get('/auth/profile')
    check("GET /auth/profile post-logout → 302", r.status_code == 302, str(r.status_code))

total = len(results)
passed = sum(results)
print(f"\n{'='*55}")
print(f"  Resultado: {passed}/{total} tests pasados {'✅' if passed == total else '⚠️'}")
print(f"{'='*55}")
sys.exit(0 if passed == total else 1)
