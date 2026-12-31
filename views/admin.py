import os
import secrets
import uuid
from collections.abc import Iterator
from datetime import datetime, timezone
from functools import wraps
from typing import TypeVar, Callable, Any, cast
from urllib.parse import urlsplit

import structlog
from flask import (
    Blueprint, Response, render_template, redirect, url_for, request, flash, abort, jsonify,
    current_app, make_response, stream_with_context,
)
from flask_login import login_required, current_user
from flask.typing import ResponseReturnValue
from models import db
from models.post import AI_ASSISTED, AI_GENERATED, Post
from models.user import User
from utils.ai import AIDisabledError, AIError, NullProvider, TextRequest, get_ai_provider
from utils.ai.assist import (
    ASSIST_ACTIONS, build_assist_request, build_metadata_request, clean_assist_output, normalize_metadata,
    parse_assist_form, parse_metadata_form,
)
from utils.ai.drafts import (
    CONTEXT_MAX, DRAFT_FORM_FIELDS, INSTRUCTIONS_MAX, LENGTHS, TONES, DraftOptions,
    build_draft_request, parse_draft_form, split_draft, sse_event,
)
from utils.ai.sources import SourceError, SourcePage, fetch_source_page
from utils.date_helpers import long_datetime, site_timezone
from utils.destinations.app import get_http_client
from utils.destinations.sync import outdated_message, send_states
from utils.rate_limit import rate_limited
from utils.image_helpers import optimize_image_variants_for_upload
from utils.post_search import related_posts
from utils.scheduling import ScheduleError, parse_schedule
from utils.og_image import sync_post_og_image, write_og_companion_from_jpeg_bytes

admin_bp = Blueprint('admin', __name__)
logger = structlog.get_logger(__name__)

F = TypeVar('F', bound=Callable[..., Any])


def _app_cfg() -> dict[str, Any]:
    return cast(dict[str, Any], current_app.config)


def _cfg_str(key: str) -> str:
    return str(_app_cfg()[key])


def _cfg_int(key: str, default: int) -> int:
    raw = _app_cfg().get(key, default)
    return int(raw) if isinstance(raw, (int, float)) else default


def _cfg_set_str(key: str, default: set[str]) -> set[str]:
    raw = _app_cfg().get(key, default)
    if isinstance(raw, set):
        return cast(set[str], raw)
    return default


def current_admin() -> User:
    return cast(User, current_user)


def admin_required(func: F) -> F:
    """Decorador: requiere usuario autenticado y con is_admin=True."""
    @wraps(func)
    @login_required
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if not current_admin().is_admin:
            abort(403)
        return func(*args, **kwargs)
    return cast(F, wrapper)


def ai_disabled_message() -> str | None:
    """Motivo legible si la IA está desactivada; None si está disponible."""
    provider = get_ai_provider()
    if isinstance(provider, NullProvider):
        return AIDisabledError(provider.reason).user_message
    return None


def ai_rate_limit() -> int:
    """Peticiones de IA por administrador y hora (AI_RATE_LIMIT_PER_HOUR, 20 por defecto)."""
    raw = _app_cfg().get('AI_RATE_LIMIT_PER_HOUR')
    try:
        value = int(str(raw)) if raw is not None else 20
    except ValueError:
        return 20
    return value if value > 0 else 20


def ai_user_key() -> str:
    return str(current_admin().id)


def _ai_assisted_in_form() -> bool:
    """El editor marca ai_assisted=1 cuando el autor acepta una propuesta de la IA."""
    return request.form.get('ai_assisted') == '1'


def _apply_schedule(post: Post) -> bool:
    """Programa la entrada con la fecha del formulario; si no vale, avisa y la deja como estaba."""
    try:
        post.scheduled_at = parse_schedule(request.form.get('scheduled_at', ''))
    except ScheduleError as exc:
        kept = (f'Sigue programada para el {long_datetime(post.scheduled_at)}.' if post.scheduled_at
                else 'Se ha guardado como borrador, sin programar.')
        flash(f'{exc.message} {kept}', 'error')
        return False
    return True


def _render_post_form(post: Post | None) -> str:
    """Formulario de entrada con el panel del asistente de IA."""
    return render_template(
        'admin/post_form.html',
        post=post,
        assist_actions=ASSIST_ACTIONS,
        outdated_message=outdated_message(send_states([post]).get(post.id, [])) if post else None,
        ai_disabled_message=ai_disabled_message(),
        timezone_name=site_timezone().key,
    )


# ── Dashboard de posts ───────────────────────────────────────────────────────

@admin_bp.route('/')
@admin_required
def dashboard() -> ResponseReturnValue:
    posts = cast(list[Post], Post.query.order_by(Post.created_at.desc()).all())
    published = sum(1 for p in posts if p.is_published)
    scheduled = sum(1 for p in posts if p.scheduled_at)
    pending_users = User.query.filter_by(is_approved=False, is_active=True).count()
    return render_template('admin/dashboard.html',
                           posts=posts,
                           published=published,
                           scheduled=scheduled,
                           outdated={post_id: outdated_message(states)
                                     for post_id, states in send_states(posts).items()},
                           pending_users=pending_users,
                           ai_disabled_message=ai_disabled_message())


@admin_bp.route('/post/new', methods=['GET', 'POST'])
@admin_required
def post_new() -> ResponseReturnValue:
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        summary = request.form.get('summary', '').strip()
        tags = request.form.get('tags', '').strip()
        action = request.form.get('action', 'draft')

        if not title or not content:
            flash('El título y el contenido son obligatorios.', 'error')
            return _render_post_form(None)

        slug = Post.create_slug(title)
        post = Post(
            title=title,
            content=content,
            summary=summary or None,
            slug=slug,
            tags=tags or None,
            user_id=current_admin().id,
            ai_assistance=AI_ASSISTED if _ai_assisted_in_form() else None,
        )
        if action == 'publish':
            post.publish()
        schedule_ok = _apply_schedule(post) if action == 'schedule' else True

        db.session.add(post)
        db.session.commit()
        try:
            sync_post_og_image(post)
        except Exception as e:
            logger.warning('og_sync_failed', error=str(e), post_id=post.id)
        if action == 'preview':
            return redirect(url_for('admin.post_preview', post_id=post.id))
        if not schedule_ok:
            return redirect(url_for('admin.post_edit', post_id=post.id))
        if post.scheduled_at:
            flash(f'Post "{title}" programado para el {long_datetime(post.scheduled_at)}.', 'success')
        else:
            flash(f'Post "{title}" {"publicado" if post.is_published else "guardado como borrador"}.', 'success')
        return redirect(url_for('admin.dashboard'))

    return _render_post_form(None)


# ── Nueva entrada con IA (GEN-01) ────────────────────────────────────────────

DraftEvent = tuple[str, dict[str, object]]


def _fetch_source(options: DraftOptions) -> SourcePage | None:
    """Descarga la URL de referencia, si la hay; lanza ``SourceError`` con el motivo."""
    if not options.source_url:
        return None
    page = fetch_source_page(get_http_client(), options.source_url)
    logger.info('ai_draft_source_fetched', host=urlsplit(page.url).hostname,
                chars=len(page.text), truncated=page.truncated)
    return page


def generate_draft_events(
    text_request: TextRequest,
    user_id: int,
    *,
    fallback_title: str,
    title: str | None = None,
    summary: str | None = None,
    tags: str | None = None,
) -> Iterator[DraftEvent]:
    """Genera un borrador y lo guarda solo si la IA terminó sin error; nunca lo publica.

    Emite ('chunk', {text}), y al final ('done', {post_id, edit_url}) o
    ('error', {message}). Si el consumidor abandona (GeneratorExit), no se guarda nada.
    ``title``, si se da, manda sobre el que escriba la IA.
    """
    parts: list[str] = []
    try:
        for chunk in get_ai_provider().stream_text(text_request):
            parts.append(chunk)
            yield 'chunk', {'text': chunk}
        ai_title, content = split_draft(''.join(parts), fallback_title)
        final_title = title or ai_title
        post = Post(
            title=final_title,
            content=content,
            slug=Post.create_slug(final_title),
            user_id=user_id,
            summary=summary or None,
            tags=tags or None,
            ai_assistance=AI_GENERATED,
        )
        db.session.add(post)
        db.session.commit()
    except AIError as exc:
        yield 'error', {'message': exc.user_message}
        return
    except Exception:
        db.session.rollback()
        logger.exception('ai_draft_failed')
        yield 'error', {'message': 'No se ha podido crear el borrador. Inténtalo de nuevo.'}
        return

    try:
        sync_post_og_image(post)
    except Exception as e:
        logger.warning('og_sync_failed', error=str(e), post_id=post.id)
    logger.info('ai_draft_saved', post_id=post.id)
    yield 'done', {'post_id': post.id, 'edit_url': url_for('admin.post_edit', post_id=post.id)}


def _draft_events(
    options: DraftOptions, user_id: int, source: SourcePage | None = None
) -> Iterator[DraftEvent]:
    """Borrador de «Nueva entrada con IA»."""
    fallback = options.topic or (source.title if source else '') or options.fallback_title
    return generate_draft_events(
        build_draft_request(options, source), user_id, fallback_title=fallback
    )


def _render_post_ai(form: dict[str, str] | None = None, status: int = 200) -> ResponseReturnValue:
    return render_template(
        'admin/post_ai.html',
        form=form or {},
        tones=TONES,
        lengths=LENGTHS,
        instructions_max=INSTRUCTIONS_MAX,
        context_max=CONTEXT_MAX,
        ai_disabled_message=ai_disabled_message(),
    ), status


AI_RATE_LIMIT_MESSAGE = 'Has alcanzado el límite de peticiones de IA por hora. Inténtalo más tarde.'


def _post_ai_rate_limited() -> ResponseReturnValue:
    """Límite de IA superado sin JavaScript: el formulario vuelve con lo escrito y el motivo."""
    flash(AI_RATE_LIMIT_MESSAGE, 'error')
    return _render_post_ai({key: request.form.get(key, '') for key in DRAFT_FORM_FIELDS}, 429)


@admin_bp.route('/post/ai', methods=['GET', 'POST'])
@admin_required
@rate_limited(ai_rate_limit, scope='ai', key_func=ai_user_key, on_limit=_post_ai_rate_limited)
def post_ai() -> ResponseReturnValue:
    """Formulario y envío sin JavaScript: genera entero, guarda y redirige."""
    if request.method == 'GET':
        return _render_post_ai()

    form = {key: request.form.get(key, '') for key in DRAFT_FORM_FIELDS}
    disabled = ai_disabled_message()
    if disabled:
        flash(disabled, 'error')
        return _render_post_ai(form, 503)
    options = parse_draft_form(request.form)
    if isinstance(options, list):
        for error in options:
            flash(error, 'error')
        return _render_post_ai(form, 400)
    try:
        source = _fetch_source(options)
    except SourceError as exc:
        flash(exc.message, 'error')
        return _render_post_ai(form, 400)

    for name, data in _draft_events(options, current_admin().id, source):
        if name == 'done':
            return redirect(str(data['edit_url']))
        if name == 'error':
            flash(str(data['message']), 'error')
            return _render_post_ai(form)
    return _render_post_ai(form)


@admin_bp.route('/post/ai/stream', methods=['POST'])
@admin_required
@rate_limited(ai_rate_limit, scope='ai', key_func=ai_user_key)
def post_ai_stream() -> ResponseReturnValue:
    """Genera el borrador en streaming (Server-Sent Events)."""
    disabled = ai_disabled_message()
    if disabled:
        return jsonify({'error': disabled}), 503
    options = parse_draft_form(request.form)
    if isinstance(options, list):
        return jsonify({'errors': options}), 400
    try:
        source = _fetch_source(options)
    except SourceError as exc:
        return jsonify({'errors': [exc.message]}), 400

    user_id = current_admin().id

    def events() -> Iterator[str]:
        for name, data in _draft_events(options, user_id, source):
            yield sse_event(name, data)

    return Response(
        stream_with_context(events()),
        mimetype='text/event-stream',
        headers={'X-Accel-Buffering': 'no', 'Cache-Control': 'no-cache'},
    )


# ── Asistente del editor (GEN-02, GEN-03) ────────────────────────────────────

def _assist_events(text_request: TextRequest) -> Iterator[DraftEvent]:
    """Propuesta en streaming: ('chunk', {text}) y al final ('done', {text}) o ('error', {message}).

    No guarda nada: el autor decide en el navegador si acepta la propuesta.
    """
    parts: list[str] = []
    try:
        for chunk in get_ai_provider().stream_text(text_request):
            parts.append(chunk)
            yield 'chunk', {'text': chunk}
        text = clean_assist_output(''.join(parts))
    except AIError as exc:
        yield 'error', {'message': exc.user_message}
        return
    except Exception:
        logger.exception('ai_assist_failed', operation=text_request.operation_name)
        yield 'error', {'message': 'La IA no ha podido completar la propuesta. Inténtalo de nuevo.'}
        return
    yield 'done', {'text': text}


@admin_bp.route('/post/ai/assist', methods=['POST'])
@admin_required
@rate_limited(ai_rate_limit, scope='ai', key_func=ai_user_key)
def post_ai_assist() -> ResponseReturnValue:
    """Reescribe, resume o corrige un texto y devuelve la propuesta en streaming (SSE)."""
    disabled = ai_disabled_message()
    if disabled:
        return jsonify({'error': disabled}), 503
    options = parse_assist_form(request.form)
    if isinstance(options, list):
        return jsonify({'errors': options}), 400

    text_request = build_assist_request(options)

    def events() -> Iterator[str]:
        for name, data in _assist_events(text_request):
            yield sse_event(name, data)

    return Response(
        stream_with_context(events()),
        mimetype='text/event-stream',
        headers={'X-Accel-Buffering': 'no', 'Cache-Control': 'no-cache'},
    )


@admin_bp.route('/post/ai/metadata', methods=['POST'])
@admin_required
@rate_limited(ai_rate_limit, scope='ai', key_func=ai_user_key)
def post_ai_metadata() -> ResponseReturnValue:
    """Propone título, meta description y etiquetas para el artículo (JSON)."""
    disabled = ai_disabled_message()
    if disabled:
        return jsonify({'error': disabled}), 503
    data = parse_metadata_form(request.form)
    if isinstance(data, list):
        return jsonify({'errors': data}), 400
    try:
        structured = get_ai_provider().generate_structured(build_metadata_request(data))
        suggestion = normalize_metadata(structured.value, data.title)
    except AIError as exc:
        return jsonify({'error': exc.user_message}), 502
    return jsonify({
        'title': suggestion.title,
        'meta_description': suggestion.meta_description,
        'tags': suggestion.tags_csv,
    })


@admin_bp.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
@admin_required
def post_edit(post_id: int) -> ResponseReturnValue:
    post = Post.query.get_or_404(post_id)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        summary = request.form.get('summary', '').strip()
        tags = request.form.get('tags', '').strip()
        action = request.form.get('action', 'draft')

        if not title or not content:
            flash('El título y el contenido son obligatorios.', 'error')
            return _render_post_form(post)

        post.title = title
        post.content = content
        post.summary = summary or None
        post.tags = tags or None
        post.updated_at = datetime.now(timezone.utc)
        if post.ai_assistance is None and _ai_assisted_in_form():
            post.ai_assistance = AI_ASSISTED

        if action == 'publish' and not post.is_published:
            post.publish()
        elif action == 'draft':
            post.unpublish()  # también quita la programación
        # Si se publicó mientras se editaba, «Programar» solo guarda los cambios
        schedule_ok = _apply_schedule(post) if action == 'schedule' and not post.is_published else True

        db.session.commit()
        try:
            sync_post_og_image(post)
        except Exception as e:
            logger.warning('og_sync_failed', error=str(e), post_id=post.id)
        if action == 'preview':
            return redirect(url_for('admin.post_preview', post_id=post.id))
        if not schedule_ok:
            return redirect(url_for('admin.post_edit', post_id=post.id))
        if post.scheduled_at:
            flash(f'Post "{title}" programado para el {long_datetime(post.scheduled_at)}.', 'success')
        else:
            flash(f'Post "{title}" actualizado.', 'success')
        return redirect(url_for('admin.dashboard'))

    return _render_post_form(post)


@admin_bp.route('/post/<int:post_id>/preview')
@admin_required
def post_preview(post_id: int) -> ResponseReturnValue:
    """La entrada tal como se verá publicada, también si es un borrador. Solo admins; no suma visitas."""
    post = Post.query.get_or_404(post_id)
    response = make_response(
        render_template('post_detail.html', post=post, related=related_posts(post), preview=True)
    )
    response.headers['X-Robots-Tag'] = 'noindex, nofollow'
    response.headers['Cache-Control'] = 'no-store'
    return response


@admin_bp.route('/post/<int:post_id>/delete', methods=['POST'])
@admin_required
def post_delete(post_id: int) -> ResponseReturnValue:
    post = Post.query.get_or_404(post_id)
    title = post.title
    db.session.delete(post)
    db.session.commit()
    flash(f'Post "{title}" eliminado.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/post/<int:post_id>/toggle', methods=['POST'])
@admin_required
def post_toggle(post_id: int) -> ResponseReturnValue:
    post = Post.query.get_or_404(post_id)
    if post.is_published:
        post.unpublish()
        flash(f'"{post.title}" despublicado.', 'success')
    else:
        post.publish()
        flash(f'"{post.title}" publicado.', 'success')
    db.session.commit()
    return redirect(url_for('admin.dashboard'))


# ── Gestión de usuarios ──────────────────────────────────────────────────────

@admin_bp.route('/users')
@admin_required
def users() -> ResponseReturnValue:
    filter_status = request.args.get('filter', 'all')

    query = User.query.order_by(User.created_at.desc())
    if filter_status == 'pending':
        query = query.filter_by(is_approved=False, is_active=True)
    elif filter_status == 'active':
        query = query.filter_by(is_approved=True, is_active=True)
    elif filter_status == 'inactive':
        query = query.filter_by(is_active=False)

    all_users = cast(list[User], query.all())
    pending_count = User.query.filter_by(is_approved=False, is_active=True).count()

    return render_template('admin/users.html',
                           users=all_users,
                           filter_status=filter_status,
                           pending_count=pending_count)


@admin_bp.route('/users/new', methods=['GET', 'POST'])
@admin_required
def user_new() -> ResponseReturnValue:
    """Alta de un usuario por el admin: queda aprobado y activo desde el principio."""
    if request.method == 'GET':
        return render_template('admin/user_new.html', form_data={})

    username   = request.form.get('username', '').strip()
    first_name = request.form.get('first_name', '').strip()
    last_name  = request.form.get('last_name', '').strip()
    email      = request.form.get('email', '').strip().lower()
    is_admin   = request.form.get('is_admin') == 'on'
    password   = request.form.get('password', '')
    password2  = request.form.get('password2', '')
    invite     = not (password or password2)

    from utils.mail import mail_config_status, send_invite_email

    errors: list[str] = []
    if not username or len(username) < 3:
        errors.append('El nombre de usuario debe tener al menos 3 caracteres.')
    if not email or '@' not in email:
        errors.append('Introduce un email válido.')
    if User.query.filter_by(username=username).first():
        errors.append('Ese nombre de usuario ya está en uso.')
    if User.query.filter_by(email=email).first():
        errors.append('Ese email ya está registrado.')
    if invite and not mail_config_status()['configured']:
        errors.append(
            'El correo no está configurado, así que no se puede enviar el enlace para elegir '
            'contraseña. Escribe una contraseña inicial.'
        )
    if not invite:
        if len(password) < 8:
            errors.append('La contraseña debe tener al menos 8 caracteres.')
        if password != password2:
            errors.append('Las contraseñas no coinciden.')

    if errors:
        for e in errors:
            flash(e, 'error')
        return render_template('admin/user_new.html', form_data=request.form)

    user = User.create_user(
        username=username,
        email=email,
        # Con invitación, una contraseña aleatoria que nadie conoce hasta que el usuario elige la suya
        password=password if not invite else secrets.token_urlsafe(32),
        first_name=first_name or None,
        last_name=last_name or None,
        is_admin=is_admin,
        is_approved=True,
        is_active=True,
    )
    db.session.add(user)
    db.session.commit()
    logger.info('user_created_by_admin', user_id=user.id, admin_id=current_admin().id, invite=invite)

    if not invite:
        flash(f'Usuario "{user.username}" creado. Ya puede entrar con la contraseña que le has puesto.', 'success')
    elif _queue_user_notification(send_invite_email, user, 'invite_email_failed'):
        flash(
            f'Usuario "{user.username}" creado. Le estamos enviando un email para que elija su contraseña.',
            'success',
        )
    else:
        flash(
            f'Usuario "{user.username}" creado, pero no se ha podido enviar el email. '
            'Ponle una contraseña desde «Editar» y díselo por otro medio.',
            'warning',
        )
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@admin_required
def user_edit(user_id: int) -> ResponseReturnValue:
    """Edición completa de un usuario por parte del admin."""
    user = User.query.get_or_404(user_id)

    if request.method == 'POST':
        username   = request.form.get('username', '').strip()
        first_name = request.form.get('first_name', '').strip()
        last_name  = request.form.get('last_name', '').strip()
        email      = request.form.get('email', '').strip().lower()
        is_admin   = request.form.get('is_admin') == 'on'
        is_approved = request.form.get('is_approved') == 'on'
        is_active  = request.form.get('is_active') == 'on'
        password   = request.form.get('password', '')
        password2  = request.form.get('password2', '')

        errors: list[str] = []
        if not username or len(username) < 3:
            errors.append('El nombre de usuario debe tener al menos 3 caracteres.')
        if not email or '@' not in email:
            errors.append('Introduce un email válido.')

        # Unicidad excluyendo el propio usuario
        dup_user = cast(User | None, User.query.filter_by(username=username).first())
        if dup_user and dup_user.id != user.id:
            errors.append('Ese nombre de usuario ya está en uso.')
        dup_email = cast(User | None, User.query.filter_by(email=email).first())
        if dup_email and dup_email.id != user.id:
            errors.append('Ese email ya está en uso por otra cuenta.')

        # Cambio de contraseña opcional
        change_password = bool(password or password2)
        if change_password:
            if len(password) < 8:
                errors.append('La contraseña debe tener al menos 8 caracteres.')
            if password != password2:
                errors.append('Las contraseñas no coinciden.')

        # Evitar que el admin se quite a sí mismo el rol de admin
        if user.id == current_admin().id and not is_admin:
            errors.append('No puedes quitarte el rol de administrador a ti mismo.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('admin/user_edit.html', user=user)

        user.username   = username
        user.first_name = first_name or None
        user.last_name  = last_name or None
        user.email      = email
        user.is_admin   = is_admin
        user.is_approved = is_approved
        user.is_active  = is_active
        if change_password:
            user.set_password(password)

        db.session.commit()
        flash(f'Usuario "{user.username}" actualizado correctamente.', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/user_edit.html', user=user)


def _queue_user_notification(send: Callable[[User], None], user: User, event: str) -> bool:
    """Encola un email de notificación al usuario; False si el correo no está configurado o falla al encolar.

    El envío SMTP ocurre en un hilo aparte, así que True solo garantiza que el
    mensaje quedó encolado, no que llegue.
    """
    from utils.mail import mail_config_status

    if not mail_config_status()['configured']:
        logger.warning(event, error='mail_not_configured', user_id=user.id)
        return False
    try:
        send(user)
    except Exception as e:
        logger.warning(event, error=str(e), user_id=user.id)
        return False
    return True


@admin_bp.route('/users/<int:user_id>/approve', methods=['POST'])
@admin_required
def user_approve(user_id: int) -> ResponseReturnValue:
    user = User.query.get_or_404(user_id)
    if user.id == current_admin().id:
        flash('No puedes modificar tu propia cuenta desde aquí.', 'warning')
        return redirect(url_for('admin.users'))

    user.is_approved = True
    user.is_active = True
    db.session.commit()

    from utils.mail import send_approved_email

    if _queue_user_notification(send_approved_email, user, 'approval_email_failed'):
        flash(f'Usuario "{user.username}" aprobado. Se le está enviando un email de aviso.', 'success')
    else:
        flash(
            f'Usuario "{user.username}" aprobado, pero no se ha podido enviar el email de aviso. '
            'Avísale por otro medio.',
            'warning',
        )
    return redirect(url_for('admin.users', filter='pending'))


@admin_bp.route('/users/<int:user_id>/reject', methods=['POST'])
@admin_required
def user_reject(user_id: int) -> ResponseReturnValue:
    user = User.query.get_or_404(user_id)
    if user.id == current_admin().id:
        flash('No puedes modificar tu propia cuenta desde aquí.', 'warning')
        return redirect(url_for('admin.users'))

    user.is_approved = False
    user.is_active = False
    db.session.commit()

    from utils.mail import send_rejected_email

    flash(f'Usuario "{user.username}" rechazado/desactivado.', 'success')
    if not _queue_user_notification(send_rejected_email, user, 'rejection_email_failed'):
        flash('No se ha podido enviar el email de aviso al usuario.', 'warning')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/toggle-admin', methods=['POST'])
@admin_required
def user_toggle_admin(user_id: int) -> ResponseReturnValue:
    user = User.query.get_or_404(user_id)
    if user.id == current_admin().id:
        flash('No puedes cambiar tu propio rol de administrador.', 'warning')
        return redirect(url_for('admin.users'))

    user.is_admin = not user.is_admin
    db.session.commit()
    role = 'administrador' if user.is_admin else 'usuario'
    flash(f'"{user.username}" ahora es {role}.', 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@admin_required
def user_delete(user_id: int) -> ResponseReturnValue:
    user = User.query.get_or_404(user_id)
    if user.id == current_admin().id:
        flash('No puedes eliminar tu propia cuenta.', 'warning')
        return redirect(url_for('admin.users'))

    username = user.username
    db.session.delete(user)
    db.session.commit()
    flash(f'Usuario "{username}" eliminado permanentemente.', 'success')
    return redirect(url_for('admin.users'))


# ── Upload de imágenes (EasyMDE) ─────────────────────────────────────────────

@admin_bp.route('/upload-image', methods=['POST'])
@admin_required
def upload_image() -> ResponseReturnValue:
    """Recibe una imagen desde EasyMDE y la guarda en static/uploads/."""
    if 'image' not in request.files:
        return jsonify({'error': 'No se recibió ningún fichero'}), 400

    file = request.files['image']
    filename = file.filename or ''
    if filename == '':
        return jsonify({'error': 'Nombre de fichero vacío'}), 400

    # Validar extensión
    allowed = _cfg_set_str('ALLOWED_IMAGE_EXTENSIONS', {'jpg', 'jpeg', 'png', 'gif', 'webp'})
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if ext not in allowed:
        return jsonify({'error': f'Tipo no permitido. Usa: {", ".join(sorted(allowed))}'}), 400

    # Validar tamaño (leer en memoria y comprobar)
    max_size = _cfg_int('UPLOAD_MAX_IMAGE_SIZE', 5 * 1024 * 1024)
    file.seek(0, 2)  # ir al final
    size = file.tell()
    file.seek(0)     # volver al inicio
    if size > max_size:
        return jsonify({'error': f'Imagen demasiado grande (máx {max_size // 1024 // 1024} MB)'}), 400

    # Validar que es una imagen real con Pillow
    try:
        import io
        from PIL import Image
        raw_bytes = file.read()
        img = Image.open(io.BytesIO(raw_bytes))
        img.verify()
    except Exception:
        return jsonify({'error': 'El fichero no es una imagen válida'}), 400

    max_optimized = _cfg_int('UPLOAD_OPTIMIZED_MAX_BYTES', 200_000)
    try:
        variants = optimize_image_variants_for_upload(raw_bytes, max_bytes=max_optimized)
    except Exception as e:
        logger.error("image_optimize_failed", error=str(e))
        return jsonify({'error': 'No se pudo procesar la imagen'}), 400

    for fmt, data in (
        ('jpeg', variants.jpeg),
        ('webp', variants.webp),
        *([('avif', variants.avif)] if variants.avif is not None else []),
    ):
        if len(data) > max_optimized:
            logger.warning(
                'image_optimize_over_budget',
                format=fmt,
                optimized_bytes=len(data),
                max_bytes=max_optimized,
            )

    file_id = uuid.uuid4().hex
    jpg_name = f'{file_id}.jpg'
    webp_name = f'{file_id}.webp'
    avif_name = f'{file_id}.avif'
    og_name = f'{file_id}.og.jpg'
    upload_folder = _cfg_str('UPLOAD_FOLDER')
    os.makedirs(upload_folder, exist_ok=True)
    with open(os.path.join(upload_folder, jpg_name), 'wb') as out:
        out.write(variants.jpeg)
    try:
        write_og_companion_from_jpeg_bytes(variants.jpeg, upload_folder, og_name)
    except OSError as e:
        logger.warning('og_write_failed', error=str(e))
    try:
        with open(os.path.join(upload_folder, webp_name), 'wb') as out:
            out.write(variants.webp)
    except OSError as e:
        logger.warning('webp_write_failed', error=str(e))
    if variants.avif is not None:
        try:
            with open(os.path.join(upload_folder, avif_name), 'wb') as out:
                out.write(variants.avif)
        except OSError as e:
            logger.warning('avif_write_failed', error=str(e))

    # EasyMDE espera: { "data": { "filePath": "<url>" } }
    url = url_for('static', filename=f'uploads/{jpg_name}')
    return jsonify({'data': {'filePath': url}}), 200


# ── Exportación WXR (WordPress) ──────────────────────────────────────────────

@admin_bp.route('/export')
@admin_required
def export() -> ResponseReturnValue:
    """Página de opciones de exportación."""
    total = Post.query.count()
    published = Post.query.filter_by(is_published=True).count()
    drafts = total - published
    return render_template('admin/export.html',
                           total=total,
                           published=published,
                           drafts=drafts)


@admin_bp.route('/export/download')
@admin_required
def export_download() -> ResponseReturnValue:
    """Genera y descarga el fichero WXR."""
    from flask import Response
    from utils.wxr import generate_wxr

    # Parámetros del formulario
    filter_type = request.args.get('filter', 'published')   # all | published | drafts
    site_url    = request.args.get('site_url', '').strip() or 'https://example.com'
    site_title  = request.args.get('site_title', '').strip() or 'Blog exportado'

    # Selección de posts
    query = Post.query.order_by(Post.published_at.desc(), Post.created_at.desc())
    if filter_type == 'published':
        query = query.filter_by(is_published=True)
    elif filter_type == 'drafts':
        query = query.filter_by(is_published=False)
    # 'all' → sin filtro adicional

    posts = cast(list[Post], query.all())

    if not posts:
        flash('No hay posts que exportar con ese filtro.', 'warning')
        return redirect(url_for('admin.export'))

    xml_bytes = generate_wxr(posts, site_url=site_url, site_title=site_title)

    timestamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    filename  = f'wordpress-export-{timestamp}.xml'

    return Response(
        xml_bytes,
        mimetype='application/xml; charset=utf-8',
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Content-Length': str(len(xml_bytes)),
        }
    )
