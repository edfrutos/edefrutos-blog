from flask import Blueprint, render_template, request, redirect, url_for
from flask.typing import ResponseReturnValue
from models.post import Post

main_bp = Blueprint('main', __name__)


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


@main_bp.route('/post/<slug>')
def post_detail(slug: str) -> ResponseReturnValue:
    """Detalle de un post individual."""
    post = Post.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.increment_views()
    return render_template('post_detail.html', post=post)
