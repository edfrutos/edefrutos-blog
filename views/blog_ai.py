"""Blog completo con IA y ajustes del blog (mismo blueprint que el resto del admin).

La IA propone; el administrador revisa, guarda los textos del blog y elige qué entradas
se generan. Las entradas se guardan siempre como borrador.
"""

from __future__ import annotations

from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from contextvars import copy_context

import structlog
from flask import Response, flash, jsonify, redirect, render_template, request, stream_with_context, url_for
from flask.typing import ResponseReturnValue

from utils.ai import AIError, AIProvider, StructuredRequest, get_ai_provider
from utils.ai.blog_plan import (
    BRIEF_MAX,
    ENTRIES_DEFAULT,
    ENTRIES_MAX,
    ENTRIES_MIN,
    BlogPlan,
    PlanOptions,
    build_entry_request,
    build_plan_request,
    normalize_plan,
    parse_entry_form,
    parse_plan_form,
    tags_to_csv,
)
from utils.ai.drafts import INSTRUCTIONS_MAX, LENGTHS, TONES, sse_event
from utils.rate_limit import rate_limited
from utils.seo_helpers import site_meta_description, site_meta_title
from utils.site_settings import (
    SITE_DESCRIPTION_MAX,
    SITE_INTRO_MAX,
    SITE_NAME_MAX,
    SiteIdentity,
    get_site_identity,
    parse_site_settings_form,
    save_site_identity,
)
from views.admin import (
    admin_bp,
    admin_required,
    ai_disabled_message,
    ai_rate_limit,
    ai_user_key,
    current_admin,
    generate_draft_events,
)

logger = structlog.get_logger(__name__)

# La propuesta llega entera, no en streaming: los latidos evitan que el proxy corte
# la conexión por inactividad (60 s por defecto en Nginx).
HEARTBEAT_SECONDS = 10.0
HEARTBEAT = ': ping\n\n'

_IDENTITY_LIMITS = {
    'name_max': SITE_NAME_MAX,
    'description_max': SITE_DESCRIPTION_MAX,
    'intro_max': SITE_INTRO_MAX,
}


def _sse_response(events: Iterator[str]) -> Response:
    return Response(
        stream_with_context(events),
        mimetype='text/event-stream',
        headers={'X-Accel-Buffering': 'no', 'Cache-Control': 'no-cache'},
    )


# ── Ajustes del blog ─────────────────────────────────────────────────────────

@admin_bp.route('/blog/settings', methods=['GET', 'POST'])
@admin_required
def blog_settings() -> ResponseReturnValue:
    """Nombre, descripción y presentación. Responde JSON a la pantalla de «Crear blog con IA»."""
    if request.method == 'GET':
        return _render_settings(get_site_identity())

    wants_json = request.accept_mimetypes.best == 'application/json'
    identity = parse_site_settings_form(request.form)
    if isinstance(identity, list):
        if wants_json:
            return jsonify({'errors': identity}), 400
        for error in identity:
            flash(error, 'error')
        typed = SiteIdentity(**{key: request.form.get(key, '') for key in ('name', 'description', 'intro')})
        return _render_settings(typed, 400)

    save_site_identity(identity)
    logger.info('site_settings_saved', user_id=current_admin().id)
    if wants_json:
        return jsonify({'name': site_meta_title()})
    flash('Ajustes del blog guardados.', 'success')
    return redirect(url_for('admin.blog_settings'))


def _render_settings(identity: SiteIdentity, status: int = 200) -> ResponseReturnValue:
    return render_template(
        'admin/blog_settings.html',
        identity=identity,
        current_name=site_meta_title(),
        current_description=site_meta_description(),
        **_IDENTITY_LIMITS,
    ), status


# ── Crear blog con IA ────────────────────────────────────────────────────────

@admin_bp.route('/blog/ai')
@admin_required
def blog_ai() -> ResponseReturnValue:
    """Pantalla del encargo; la propuesta y las entradas se piden con JavaScript."""
    return render_template(
        'admin/blog_ai.html',
        tones=TONES,
        lengths=LENGTHS,
        prompt_max=INSTRUCTIONS_MAX,
        entries_min=ENTRIES_MIN,
        entries_max=ENTRIES_MAX,
        entries_default=ENTRIES_DEFAULT,
        ai_limit=ai_rate_limit(),
        ai_disabled_message=ai_disabled_message(),
    )


def _wait_for_plan(
    provider: AIProvider, plan_request: StructuredRequest[BlogPlan]
) -> Iterator[BlogPlan | None]:
    """Pide la propuesta en otro hilo: emite None mientras espera y, al final, el resultado."""
    executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='ai-blog-plan')
    try:
        # El contexto copiado conserva el request_id en el registro de la llamada
        future: Future[BlogPlan] = executor.submit(
            copy_context().run, lambda: provider.generate_structured(plan_request).value
        )
        while True:
            try:
                plan = future.result(timeout=HEARTBEAT_SECONDS)
            except FutureTimeout:
                if future.done():
                    raise
                yield None
            else:
                yield plan
                return
    finally:
        executor.shutdown(wait=False)


def _plan_events(options: PlanOptions) -> Iterator[str]:
    yield HEARTBEAT
    try:
        for value in _wait_for_plan(get_ai_provider(), build_plan_request(options)):
            if value is None:
                yield HEARTBEAT
                continue
            plan = normalize_plan(value, options.count)
            html = render_template(
                'admin/_blog_plan.html',
                plan=plan,
                tags_to_csv=tags_to_csv,
                current_name=site_meta_title(),
                brief_max=BRIEF_MAX,
                **_IDENTITY_LIMITS,
            )
            yield sse_event('done', {'html': html, 'entries': len(plan.entries)})
    except AIError as exc:
        yield sse_event('error', {'message': exc.user_message})
    except Exception:
        logger.exception('ai_blog_plan_failed')
        yield sse_event('error', {'message': 'No se ha podido crear la propuesta. Inténtalo de nuevo.'})


@admin_bp.route('/blog/ai/plan', methods=['POST'])
@admin_required
@rate_limited(ai_rate_limit, scope='ai', key_func=ai_user_key)
def blog_ai_plan() -> ResponseReturnValue:
    """Propone los textos del blog y la lista de entradas (SSE). No guarda nada."""
    disabled = ai_disabled_message()
    if disabled:
        return jsonify({'error': disabled}), 503
    options = parse_plan_form(request.form)
    if isinstance(options, list):
        return jsonify({'errors': options}), 400
    return _sse_response(_plan_events(options))


@admin_bp.route('/blog/ai/entry', methods=['POST'])
@admin_required
@rate_limited(ai_rate_limit, scope='ai', key_func=ai_user_key)
def blog_ai_entry() -> ResponseReturnValue:
    """Genera una entrada de la propuesta y la guarda como borrador (SSE)."""
    disabled = ai_disabled_message()
    if disabled:
        return jsonify({'error': disabled}), 503
    options = parse_entry_form(request.form, request.form.getlist('other_title'))
    if isinstance(options, list):
        return jsonify({'errors': options}), 400

    title = options.draft.topic
    events = generate_draft_events(
        build_entry_request(options),
        current_admin().id,
        fallback_title=title,
        title=title,
        summary=options.summary,
        tags=options.tags,
    )
    return _sse_response(sse_event(name, data) for name, data in events)
