from datetime import datetime
from flask import Blueprint, jsonify, request
from flask.typing import ResponseReturnValue
from flask_login import login_required, current_user
from models import db
from models.post import Post
from models.user import User

api_bp = Blueprint('api', __name__)


@api_bp.route('/status')
def status() -> ResponseReturnValue:
    return jsonify({
        'status': 'running',
        'message': 'Blog CMS API funcionando correctamente',
        'timestamp': datetime.now().isoformat(),
        'posts_published': Post.query.filter_by(is_published=True).count(),
        'users_total': User.query.count(),
    })


@api_bp.route('/posts')
def posts_list() -> ResponseReturnValue:
    """Lista pública de posts publicados."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    tag = request.args.get('tag')

    query = Post.query.filter_by(is_published=True)
    if tag:
        query = query.filter(Post.tags.contains(tag))

    posts = query.order_by(Post.published_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        'posts': [p.to_dict() for p in posts.items],
        'total': posts.total,
        'pages': posts.pages,
        'current_page': posts.page,
    })


@api_bp.route('/posts/<slug>')
def post_detail(slug: str) -> ResponseReturnValue:
    """Detalle de un post publicado."""
    post = Post.query.filter_by(slug=slug, is_published=True).first_or_404()
    return jsonify(post.to_dict(include_content=True))


@api_bp.route('/data', methods=['GET', 'POST'])
def data() -> ResponseReturnValue:
    """Endpoint genérico de datos (compatibilidad con versión anterior)."""
    if request.method == 'POST':
        data = request.get_json() or {}
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        return jsonify({
            'received': data,
            'timestamp': datetime.now().isoformat(),
            'processed_fields': list(data.keys()) if isinstance(data, dict) else [],
        })
    return jsonify({
        'message': 'Envía datos POST a este endpoint',
        'content_type': 'application/json',
    })
