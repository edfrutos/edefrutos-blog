from typing import Any, cast

from flask import Blueprint, flash, current_app, jsonify, render_template, request, redirect, url_for, Response
from flask.typing import ResponseReturnValue

from forms.contact import ContactForm
from models.post import Post
from utils.mail import enqueue_contact_email_to_admin
from utils.rate_limit import rate_limited
from utils.robots import render_robots_txt
from utils.seo_helpers import site_meta_description, site_meta_title
from utils.sitemap import collect_sitemap_urls, render_sitemap_xml

main_bp = Blueprint('main', __name__)


def _form_str(value: str | None) -> str:
    return (value or '').strip()


def _cfg_str(key: str) -> str | None:
    raw = cast(dict[str, Any], current_app.config).get(key)
    if raw is None:
        return None
    return str(raw)


@main_bp.route('/')
def index() -> ResponseReturnValue:
    """Redirige a la página principal del blog."""
    return redirect(url_for('main.blog'))


@main_bp.route('/blog')
def blog() -> ResponseReturnValue:
    """Listado público de posts con paginación."""
    page = request.args.get('page', 1, type=int)
    per_page = 5

    posts = Post.query.filter_by(is_published=True) \
                      .order_by(Post.published_at.desc()) \
                      .paginate(page=page, per_page=per_page, error_out=False)

    return render_template('blog.html', posts=posts)


@main_bp.route('/contacto', methods=['GET', 'POST'])
@rate_limited(max_calls=3, period=3600)
def contact() -> ResponseReturnValue:
    """Formulario público de contacto con honeypot y rate limit."""
    form = ContactForm()
    success_msg = 'Tu mensaje ha sido enviado. Te responderemos pronto.'

    if form.validate_on_submit():
        if form.website.data:
            flash(success_msg, 'success')
            return redirect(url_for('main.contact'))

        if not _cfg_str('ADMIN_EMAIL'):
            flash('No hemos podido enviar tu mensaje. Inténtalo más tarde.', 'error')
            return render_template('contact.html', form=form)

        enqueue_contact_email_to_admin(
            name=_form_str(form.name.data),
            email=_form_str(form.email.data),
            subject=_form_str(form.subject.data),
            message=_form_str(form.message.data),
        )
        flash(success_msg, 'success')
        return redirect(url_for('main.contact'))

    if request.method == 'POST':
        flash('Revisa los campos marcados e inténtalo de nuevo.', 'error')

    return render_template('contact.html', form=form)


@main_bp.route('/post/<slug>')
def post_detail(slug: str) -> ResponseReturnValue:
    """Detalle de un post individual."""
    post = Post.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.increment_views()
    return render_template('post_detail.html', post=post)


@main_bp.route('/sitemap.xml')
def sitemap() -> ResponseReturnValue:
    """Sitemap XML para crawlers."""
    body = render_sitemap_xml(collect_sitemap_urls())
    return Response(body, mimetype='application/xml')


@main_bp.route('/robots.txt')
def robots() -> ResponseReturnValue:
    """Directivas robots.txt para crawlers."""
    body = render_robots_txt()
    return Response(body, mimetype='text/plain')


# ── Icono y app instalable ───────────────────────────────────────────────────

@main_bp.route('/favicon.ico')
def favicon() -> ResponseReturnValue:
    """Icono en la raíz, donde lo buscan los navegadores aunque la página no lo enlace."""
    return current_app.send_static_file('images/favicon.ico')


@main_bp.route('/site.webmanifest')
def web_manifest() -> ResponseReturnValue:
    """Manifiesto para instalar el blog como app, con el nombre guardado en los ajustes."""
    version = cast(dict[str, Any], current_app.config).get('ASSET_VERSION')

    def icon(filename: str, size: str, purpose: str) -> dict[str, str]:
        src = url_for('static', filename=f'images/{filename}', v=version)
        return {'src': src, 'sizes': size, 'type': 'image/png', 'purpose': purpose}

    response = jsonify({
        'name': site_meta_title(),
        'short_name': site_meta_title(),
        'description': site_meta_description(),
        'lang': 'es-ES',
        'start_url': url_for('main.blog'),
        'scope': url_for('main.index'),
        'display': 'standalone',
        'background_color': '#f6f7f9',
        'theme_color': '#1a2332',
        'icons': [
            icon('icon-192.png', '192x192', 'any'),
            icon('icon-512.png', '512x512', 'any'),
            icon('icon-maskable-512.png', '512x512', 'maskable'),
        ],
    })
    response.mimetype = 'application/manifest+json'
    return response
