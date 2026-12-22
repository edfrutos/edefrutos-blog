"""Vista previa de entradas: los borradores se ven como publicados, solo para admins y sin indexar."""

from __future__ import annotations

from models import db
from models.post import Post
from models.user import User


def _draft(app, title: str, published: bool = False) -> int:
    with app.app_context():
        admin = User.query.filter_by(is_admin=True).first()
        post = Post(title=title, content=f'## Sección de {title}\n\nTexto con **negrita**.',
                    summary='Resumen de prueba', slug=Post.create_slug(title), tags='uno, dos',
                    user_id=admin.id)
        if published:
            post.publish()
        db.session.add(post)
        db.session.commit()
        return post.id


def _post(app, post_id: int) -> Post:
    with app.app_context():
        return db.session.get(Post, post_id)


def test_draft_preview_renders_like_the_published_page(app, logged_in_client):
    post_id = _draft(app, 'Borrador para mirar')
    response = logged_in_client.get(f'/admin/post/{post_id}/preview')
    html = response.data.decode()

    assert response.status_code == 200
    assert '<h2>Sección de Borrador para mirar</h2>' in html
    assert '<strong>negrita</strong>' in html
    assert 'Resumen de prueba' in html and 'uno' in html
    assert 'Borrador: no publicado' in html
    assert 'Sin publicar' in html
    assert f'href="/admin/post/{post_id}/edit" class="btn btn-primary btn-sm">Seguir editando' in html


def test_preview_is_not_indexed_counted_or_cached(app, logged_in_client):
    post_id = _draft(app, 'Borrador sin rastro')
    response = logged_in_client.get(f'/admin/post/{post_id}/preview')
    html = response.data.decode()

    assert response.headers['X-Robots-Tag'] == 'noindex, nofollow'
    assert response.headers['Cache-Control'] == 'no-store'
    assert '<meta name="robots" content="noindex, nofollow">' in html
    assert 'rel="canonical"' not in html
    assert 'application/ld+json' not in html
    assert 'og:title' not in html
    assert _post(app, post_id).view_count == 0


def test_draft_stays_hidden_from_the_public(app, logged_in_client):
    post_id = _draft(app, 'Borrador secreto')
    slug = _post(app, post_id).slug
    anon = app.test_client()

    assert anon.get(f'/post/{slug}').status_code == 404
    assert logged_in_client.get(f'/post/{slug}').status_code == 404


def test_non_admin_cannot_preview(app):
    post_id = _draft(app, 'Borrador de otro')
    with app.app_context():
        reader = User.create_user('lector-preview', 'lector-preview@example.com', 'Clave-segura-1',
                                  is_approved=True, is_active=True)
        db.session.add(reader)
        db.session.commit()
    client = app.test_client()
    client.post('/auth/login', data={'username': 'lector-preview', 'password': 'Clave-segura-1'})
    assert client.get(f'/admin/post/{post_id}/preview').status_code == 403


def test_published_preview_says_it_is_the_live_version(app, logged_in_client):
    post_id = _draft(app, 'Entrada ya publicada', published=True)
    html = logged_in_client.get(f'/admin/post/{post_id}/preview').data.decode()
    assert 'Es la versión guardada, la misma que ven los lectores.' in html
    assert 'Borrador: no publicado' not in html


def test_save_and_preview_new_post_creates_a_draft(app, logged_in_client):
    response = logged_in_client.post('/admin/post/new', data={
        'title': 'Nuevo con vista previa', 'content': 'Contenido nuevo', 'action': 'preview',
    })
    with app.app_context():
        post = Post.query.filter_by(title='Nuevo con vista previa').one()
        assert post.is_published is False
        assert response.headers['Location'].endswith(f'/admin/post/{post.id}/preview')


def test_save_and_preview_existing_draft_saves_and_keeps_it_draft(app, logged_in_client):
    post_id = _draft(app, 'Borrador que cambia')
    response = logged_in_client.post(f'/admin/post/{post_id}/edit', data={
        'title': 'Borrador que cambia', 'content': 'Texto corregido', 'action': 'preview',
    })
    assert response.headers['Location'].endswith(f'/admin/post/{post_id}/preview')
    post = _post(app, post_id)
    assert post.content == 'Texto corregido' and post.is_published is False
    assert 'Texto corregido' in logged_in_client.get(f'/admin/post/{post_id}/preview').data.decode()


def test_editor_and_dashboard_offer_preview(app, logged_in_client):
    draft_id = _draft(app, 'Borrador con botones')
    live_id = _draft(app, 'Publicada con botones', published=True)

    assert 'value="preview"' in logged_in_client.get('/admin/post/new').data.decode()
    draft_form = logged_in_client.get(f'/admin/post/{draft_id}/edit').data.decode()
    assert 'Guardar y ver vista previa' in draft_form
    assert f'href="/admin/post/{draft_id}/preview"' in draft_form
    # En una publicada, guardar ya cambia lo que ven los lectores: sin «Guardar y ver»
    assert 'Guardar y ver vista previa' not in logged_in_client.get(f'/admin/post/{live_id}/edit').data.decode()

    dashboard = logged_in_client.get('/admin/').data.decode()
    assert f'href="/admin/post/{draft_id}/preview"' in dashboard
    assert f'href="/admin/post/{live_id}/preview"' not in dashboard
