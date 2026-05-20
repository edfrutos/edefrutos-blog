"""Tests unitarios del modelo User (TEST-04)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from models import db
from models.user import User


def test_set_password_and_check_password(app, db_session):
    with app.app_context():
        user = User.create_user('alice', 'alice@example.com', 'secret123', is_approved=True)
        db.session.add(user)
        db.session.commit()

        assert user.check_password('secret123') is True
        assert user.check_password('wrong') is False


def test_generate_reset_token(app, db_session):
    with app.app_context():
        user = User.create_user('bob', 'bob@example.com', 'secret123', is_approved=True)
        db.session.add(user)
        db.session.commit()

        token = user.generate_reset_token()
        assert token
        assert user.reset_token == token
        assert user.reset_token_expires is not None
        now = datetime.now(timezone.utc)
        assert user.reset_token_expires > now
        assert user.reset_token_expires < now + timedelta(hours=2)


def test_verify_reset_token_valid_and_invalid(app, db_session):
    with app.app_context():
        user = User.create_user('carol', 'carol@example.com', 'secret123', is_approved=True)
        db.session.add(user)
        db.session.commit()

        token = user.generate_reset_token()
        db.session.commit()

        assert user.verify_reset_token(token) is True
        assert user.verify_reset_token('wrong-token') is False


def test_verify_reset_token_expired(app, db_session):
    with app.app_context():
        user = User.create_user('dave', 'dave@example.com', 'secret123', is_approved=True)
        db.session.add(user)
        db.session.commit()

        token = user.generate_reset_token()
        expires = user.reset_token_expires
        if expires and expires.tzinfo is None:
            user.reset_token_expires = expires.replace(tzinfo=timezone.utc) - timedelta(seconds=1)
        else:
            user.reset_token_expires = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.session.commit()

        assert user.verify_reset_token(token) is False


def test_clear_reset_token(app, db_session):
    with app.app_context():
        user = User.create_user('eve', 'eve@example.com', 'secret123', is_approved=True)
        db.session.add(user)
        db.session.commit()
        user.generate_reset_token()
        db.session.commit()

        user.clear_reset_token()
        db.session.commit()

        assert user.reset_token is None
        assert user.reset_token_expires is None


def test_can_login(app, db_session):
    with app.app_context():
        active = User.create_user(
            'frank', 'frank@example.com', 'secret123', is_approved=True, is_active=True
        )
        pending = User.create_user('grace', 'grace@example.com', 'secret123')
        inactive = User.create_user(
            'heidi', 'heidi@example.com', 'secret123', is_approved=True, is_active=False
        )
        db.session.add_all([active, pending, inactive])
        db.session.commit()

        assert active.can_login is True
        assert pending.can_login is False
        assert inactive.can_login is False


def test_to_dict(app, db_session):
    with app.app_context():
        user = User.create_user(
            'ivan',
            'ivan@example.com',
            'secret123',
            is_approved=True,
            first_name='Ivan',
            last_name='Test',
        )
        db.session.add(user)
        db.session.commit()

        data = user.to_dict()
        assert 'email' not in data
        assert data['username'] == 'ivan'
        assert data['full_name'] == 'Ivan Test'

        with_email = user.to_dict(include_email=True)
        assert with_email['email'] == 'ivan@example.com'


def test_create_user_defaults_and_kwargs(app, db_session):
    with app.app_context():
        user = User.create_user('jane', 'jane@example.com', 'secret123', is_admin=True)
        db.session.add(user)
        db.session.commit()

        assert user.is_approved is False
        assert user.is_admin is True
