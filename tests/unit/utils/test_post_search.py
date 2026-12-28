"""Tests unitarios del buscador y de los slugs de etiqueta."""

from __future__ import annotations

import pytest

from models import db
from models.post import Post
from utils.post_search import published_tags, search_post_ids, search_terms, tag_slug


def _post(user_id: int, slug: str, *, publish: bool = True, **kwargs) -> int:
    post = Post(
        title=kwargs.pop('title', slug), content=kwargs.pop('content', 'Texto.'),
        slug=slug, user_id=user_id, **kwargs,
    )
    if publish:
        post.publish()
    db.session.add(post)
    db.session.commit()
    return post.id


@pytest.mark.parametrize(('tag', 'slug'), [
    ('Diseño Web', 'diseno-web'),
    ('WordPress', 'wordpress'),
    ('C', 'c'),
    ('C++', 'c-plus-plus'),
    ('C#', 'c-sharp'),
    ('CI/CD', 'ci-cd'),
    ('***', ''),
])
def test_tag_slug(tag, slug):
    assert tag_slug(tag) == slug
    assert tag_slug(slug) == slug


def test_search_terms_drop_edge_punctuation():
    assert search_terms(' «Galería»,  ¿C++? ... ') == ['galeria', 'c++']


def test_search_ignores_accents_and_case_in_every_field(app, admin_user):
    ids = {
        _post(admin_user, 'a', title='Mi GALERÍA'),
        _post(admin_user, 'b', summary='Una galería nueva'),
        _post(admin_user, 'c', tags='fotos, Galerías'),
        _post(admin_user, 'd', content='Texto con **galería** dentro'),
    }
    _post(admin_user, 'e', title='Otra cosa')
    assert set(search_post_ids('galeria')) == ids
    assert set(search_post_ids('GALERÍA')) == ids


def test_search_requires_every_word(app, admin_user):
    both = _post(admin_user, 'a', title='Flask', content='Con Docker')
    _post(admin_user, 'b', title='Flask')
    assert search_post_ids('docker flask') == [both]


def test_search_matches_word_start_only(app, admin_user):
    found = _post(admin_user, 'a', title='Escribir con IA')
    _post(admin_user, 'b', title='Una guía de tecnología')
    assert search_post_ids('ia') == [found]


def test_search_skips_drafts_link_targets_and_empty_queries(app, admin_user):
    _post(admin_user, 'a', title='Secreto', publish=False)
    _post(admin_user, 'b', content='![foto](/static/uploads/abc123.jpg)')
    assert search_post_ids('secreto') == []
    assert search_post_ids('abc123') == []
    assert search_post_ids('  ¿? ') == []


def test_search_treats_query_as_literal(app, admin_user):
    _post(admin_user, 'a', title='Hola')
    assert search_post_ids('.*') == []
    assert search_post_ids('%') == []
    assert search_post_ids('(') == []


def test_published_tags_group_spellings_and_skip_drafts(app, admin_user):
    old = _post(admin_user, 'a', tags='diseño, Flask')
    new = _post(admin_user, 'b', tags='Diseño, diseno, ***')
    _post(admin_user, 'c', tags='Privada', publish=False)
    tags = published_tags()
    assert set(tags) == {'diseno', 'flask'}
    assert tags['diseno'].name == 'Diseño'
    assert tags['diseno'].post_ids == [new, old]
