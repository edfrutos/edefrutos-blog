"""Seed y cleanup para benchmarks de rutas con imágenes WebP."""

from __future__ import annotations

import io
import os

from flask import Flask
from PIL import Image

from models import db
from models.post import Post
from models.user import User
from utils.image_helpers import optimize_image_variants_for_upload

BENCH_SLUG = 'bench-webp-post'
BENCH_JPEG = 'bench_feat.jpg'
BENCH_WEBP = 'bench_feat.webp'
BENCH_FEATURED_URL = f'/static/uploads/{BENCH_JPEG}'


def _upload_paths(app: Flask) -> tuple[str, str, str]:
    upload_folder = str(app.config['UPLOAD_FOLDER'])
    return (
        upload_folder,
        os.path.join(upload_folder, BENCH_JPEG),
        os.path.join(upload_folder, BENCH_WEBP),
    )


def _write_bench_images(jpeg_path: str, webp_path: str) -> None:
    """Genera par JPEG+WebP sintético en disco."""
    img = Image.new('RGB', (800, 600), color=(72, 120, 200))
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=90)
    variants = optimize_image_variants_for_upload(buf.getvalue())
    with open(jpeg_path, 'wb') as jpeg_file:
        jpeg_file.write(variants.jpeg)
    with open(webp_path, 'wb') as webp_file:
        webp_file.write(variants.webp)


def seed_benchmark_post(app: Flask) -> str:
    """Crea post publicado con imagen destacada y companion WebP; retorna slug."""
    upload_folder, jpeg_path, webp_path = _upload_paths(app)
    os.makedirs(upload_folder, exist_ok=True)
    _write_bench_images(jpeg_path, webp_path)

    with app.app_context():
        admin = User.query.filter_by(username='admin').first()
        if admin is None:
            raise RuntimeError('Seed admin no encontrado — revisar _seed_admin()')

        existing = Post.query.filter_by(slug=BENCH_SLUG).first()
        if existing is not None:
            return BENCH_SLUG

        post = Post(
            title='Benchmark WebP delivery',
            content='Contenido de referencia para benchmarks.\n\n![bench](bench_feat.jpg)',
            slug=BENCH_SLUG,
            user_id=admin.id,
            summary='Post seed para métricas de rutas con imagen',
            tags='benchmark,webp',
        )
        post.featured_image_url = BENCH_FEATURED_URL
        post.publish()
        db.session.add(post)
        db.session.commit()

    return BENCH_SLUG


def cleanup_benchmark_seed(app: Flask) -> None:
    """Elimina post seed y ficheros bench_feat.* del directorio uploads."""
    upload_folder, jpeg_path, webp_path = _upload_paths(app)

    with app.app_context():
        post = Post.query.filter_by(slug=BENCH_SLUG).first()
        if post is not None:
            db.session.delete(post)
            db.session.commit()

    for path in (jpeg_path, webp_path):
        if os.path.isfile(path):
            os.remove(path)

    if os.path.isdir(upload_folder):
        remaining = [
            name for name in os.listdir(upload_folder)
            if name not in ('.gitkeep', 'avatars')
        ]
        if not remaining and not os.path.isdir(os.path.join(upload_folder, 'avatars')):
            pass
