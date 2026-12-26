"""Tests unitarios del modelo Post (TEST-04)."""

from __future__ import annotations

import os

from models import db
from models.post import Post


def test_create_slug_normalizes_and_uniques(app, admin_user, db_session):
    with app.app_context():
        slug1 = Post.create_slug('Hello World!')
        assert slug1 == 'hello-world'

        post1 = Post(
            title='Hello World!',
            content='Body',
            slug=slug1,
            user_id=admin_user,
        )
        db.session.add(post1)
        db.session.commit()

        slug2 = Post.create_slug('Hello World!')
        assert slug2 == 'hello-world-1'


def test_tag_list(app, admin_user, db_session):
    with app.app_context():
        empty = Post(title='T', content='C', slug='t-empty', user_id=admin_user)
        tagged = Post(
            title='T2',
            content='C2',
            slug='t-tags',
            user_id=admin_user,
            tags='a, b , c',
        )
        db.session.add_all([empty, tagged])
        db.session.commit()

        assert empty.tag_list == []
        assert tagged.tag_list == ['a', 'b', 'c']


def test_featured_image_url_manual_and_markdown(app, admin_user, db_session):
    with app.app_context():
        manual = Post(
            title='Manual',
            content='Sin imagen',
            slug='manual-img',
            user_id=admin_user,
        )
        uploads_dir = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(uploads_dir, exist_ok=True)
        for name, data in (('foo.jpg', b'x'), ('sample.jpg', b'y')):
            with open(os.path.join(uploads_dir, name), 'wb') as f:
                f.write(data)

        manual.featured_image_url = '/static/uploads/foo.jpg'
        db.session.add(manual)
        db.session.commit()
        assert manual.featured_image_url == '/static/uploads/foo.jpg'

        from_md = Post(
            title='MD',
            content='## Hola\n\n![alt](sample.jpg){.center}',
            slug='md-img',
            user_id=admin_user,
        )
        db.session.add(from_md)
        db.session.commit()
        assert from_md.featured_image_url == '/static/uploads/sample.jpg'

        none_img = Post(
            title='None',
            content='Solo texto',
            slug='no-img',
            user_id=admin_user,
        )
        db.session.add(none_img)
        db.session.commit()
        assert none_img.featured_image_url is None


def test_publish_and_unpublish(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='Pub',
            content='C',
            slug='pub-demo',
            user_id=admin_user,
        )
        db.session.add(post)
        db.session.commit()

        post.publish()
        db.session.commit()
        assert post.is_published is True
        assert post.published_at is not None

        post.unpublish()
        db.session.commit()
        assert post.is_published is False
        assert post.published_at is None


def test_to_dict(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='Dict',
            content='Contenido completo',
            slug='dict-demo',
            user_id=admin_user,
            tags='news',
        )
        from models.user import User

        post.author = db.session.get(User, admin_user)
        db.session.add(post)
        db.session.commit()

        data = post.to_dict()
        assert 'content' not in data
        assert data['title'] == 'Dict'
        assert set(data['author']) == {'full_name'}  # API pública: sin usuario, rol ni accesos
        assert data['tags'] == ['news']

        with_content = post.to_dict(include_content=True)
        assert with_content['content'] == 'Contenido completo'


def test_increment_views(app, admin_user, db_session):
    with app.app_context():
        post = Post(
            title='Views',
            content='C',
            slug='views-demo',
            user_id=admin_user,
        )
        db.session.add(post)
        db.session.commit()
        assert post.view_count == 0
        updated_at = post.updated_at

        post.increment_views()
        assert post.view_count == 1
        assert post.updated_at == updated_at  # leer no es modificar
