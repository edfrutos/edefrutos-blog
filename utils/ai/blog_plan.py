"""Blog completo con IA: propuesta (textos y lista de entradas) y petición de cada entrada.

Sin dependencias de Flask: lo usa ``views/blog_ai.py``. Aquí no se guarda nada.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from pydantic import BaseModel

from utils.ai.assist import normalize_tags
from utils.ai.base import AIInvalidOutputError, StructuredRequest, TextRequest
from utils.ai.drafts import (
    BLOG_ENTRY_SYSTEM,
    INSTRUCTIONS_MAX,
    TITLE_MAX,
    TONE_PROMPT,
    DraftOptions,
    build_draft_request,
    parse_draft_form,
)
from utils.seo_helpers import truncate_meta_description
from utils.site_settings import SITE_INTRO_MAX, SITE_NAME_MAX

ENTRIES_MIN = 3
ENTRIES_MAX = 10
ENTRIES_DEFAULT = 5
BRIEF_MAX = 1000
TAGS_CSV_MAX = 200  # Post.tags es String(200)

BLOG_PLAN_SYSTEM = (
    'Eres el editor jefe que diseña un blog nuevo, escrito en español de España, a partir del '
    'encargo de su autor. Propones sus textos y sus primeras entradas:\n'
    '- name: nombre del blog, breve y memorable (como mucho 60 caracteres). Si el autor ya da '
    'un nombre, úsalo tal cual.\n'
    '- description: una frase de 120 a 155 caracteres que explique de qué trata, para los '
    'buscadores.\n'
    '- intro: presentación para la portada en texto plano, sin Markdown, de 40 a 90 palabras.\n'
    '- entries: las entradas, en el orden en que conviene publicarlas. De cada una: title '
    '(concreto, como mucho 70 caracteres, sin clickbait), brief (de 2 a 4 frases con el enfoque '
    'y los puntos que debe cubrir), summary (una frase de 120 a 155 caracteres) y tags (de 2 a '
    '5 etiquetas cortas en minúsculas, reutilizadas entre entradas afines).\n'
    'Cada entrada cubre algo distinto y entre todas forman un conjunto coherente. No inventes '
    'datos personales, experiencia, cifras ni credenciales del autor que no estén en el encargo. '
    'Es una propuesta que el autor revisará y editará.'
)


class BlogPlanEntry(BaseModel):
    """Entrada propuesta por el modelo (sin normalizar)."""

    title: str
    brief: str
    summary: str
    tags: list[str]


class BlogPlan(BaseModel):
    """Respuesta estructurada del modelo (sin normalizar)."""

    name: str
    description: str
    intro: str
    entries: list[BlogPlanEntry]


@dataclass(frozen=True)
class PlanOptions:
    """Encargo ya validado."""

    count: int
    draft: DraftOptions


@dataclass(frozen=True)
class EntryOptions:
    """Entrada revisada por el autor, lista para generar."""

    draft: DraftOptions
    summary: str
    tags: str
    blog_name: str
    blog_description: str
    blog_prompt: str
    other_titles: tuple[str, ...]


# ── Propuesta ────────────────────────────────────────────────────────────────

def parse_plan_form(form: Mapping[str, str]) -> PlanOptions | list[str]:
    """Valida el encargo; devuelve las opciones o la lista de errores."""
    errors: list[str] = []
    prompt = form.get('prompt', '').strip()
    if not prompt:
        errors.append('Describe en el prompt el blog que quieres crear.')
    try:
        count = int(form.get('count', '').strip() or ENTRIES_DEFAULT)
    except ValueError:
        count = 0
    if not ENTRIES_MIN <= count <= ENTRIES_MAX:
        errors.append(f'El número de entradas debe estar entre {ENTRIES_MIN} y {ENTRIES_MAX}.')

    draft = parse_draft_form({
        'instructions': prompt or '-',  # el prompt vacío ya tiene su propio error
        'tone': form.get('tone', ''),
        'length': form.get('length', ''),
        'audience': form.get('audience', ''),
    })
    if isinstance(draft, list):
        return errors + draft
    if errors:
        return errors
    return PlanOptions(count=count, draft=draft)


def build_plan_request(options: PlanOptions) -> StructuredRequest[BlogPlan]:
    """Petición estructurada de la propuesta."""
    parts = [
        f'Encargo del autor:\n{options.draft.instructions}',
        f'Número de entradas: {options.count}.',
        f'Tono: {TONE_PROMPT[options.draft.tone]}.',
    ]
    if options.draft.audience:
        parts.append(f'Público al que se dirige:\n{options.draft.audience}')
    return StructuredRequest(
        system=BLOG_PLAN_SYSTEM,
        prompt='\n\n'.join(parts),
        operation_name='blog_plan',
        output_model=BlogPlan,
    )


def _one_line(text: str) -> str:
    return ' '.join(text.split()).strip('"«» ')


def _cut(text: str, limit: int) -> str:
    """Recorta sin partir palabras."""
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(maxsplit=1)[0] + '…'


def tags_to_csv(tags: Sequence[str]) -> str:
    """Etiquetas limpias separadas por comas, sin pasar de lo que admite ``Post.tags``."""
    csv = ''
    for tag in normalize_tags(tags):
        candidate = f'{csv}, {tag}' if csv else tag
        if len(candidate) > TAGS_CSV_MAX:
            break
        csv = candidate
    return csv


def normalize_plan(value: BlogPlan, count: int) -> BlogPlan:
    """Aplica los límites del blog y descarta entradas vacías o repetidas.

    Lanza ``AIInvalidOutputError`` si no queda nombre o ninguna entrada.
    """
    entries: list[BlogPlanEntry] = []
    seen: set[str] = set()
    for raw in value.entries:
        title = _one_line(raw.title)[:TITLE_MAX].strip()
        if not title or title.casefold() in seen:
            continue
        seen.add(title.casefold())
        entries.append(BlogPlanEntry(
            title=title,
            brief=_cut(raw.brief.strip(), BRIEF_MAX),
            summary=truncate_meta_description(_one_line(raw.summary)),
            tags=normalize_tags(raw.tags),
        ))
        if len(entries) == count:
            break
    name = _one_line(value.name)[:SITE_NAME_MAX].strip()
    if not name or not entries:
        raise AIInvalidOutputError()
    return BlogPlan(
        name=name,
        description=truncate_meta_description(_one_line(value.description)),
        intro=_cut(value.intro.strip(), SITE_INTRO_MAX),
        entries=entries,
    )


# ── Generación de una entrada ────────────────────────────────────────────────

def parse_entry_form(
    form: Mapping[str, str], other_titles: Sequence[str] = ()
) -> EntryOptions | list[str]:
    """Valida una entrada de la propuesta, quizá editada por el autor."""
    errors: list[str] = []
    title = ' '.join(form.get('title', '').split())
    brief = form.get('brief', '').strip()
    prompt = form.get('prompt', '').strip()
    if not title:
        errors.append('La entrada necesita un título.')
    elif len(title) > TITLE_MAX:
        errors.append(f'El título no puede superar {TITLE_MAX} caracteres.')
    if len(brief) > BRIEF_MAX:
        errors.append(f'El enfoque no puede superar {BRIEF_MAX} caracteres.')
    if len(prompt) > INSTRUCTIONS_MAX:
        errors.append(f'El prompt no puede superar {INSTRUCTIONS_MAX} caracteres.')

    draft = parse_draft_form({
        'instructions': brief or '-',
        'tone': form.get('tone', ''),
        'length': form.get('length', ''),
        'audience': form.get('audience', ''),
    })
    if isinstance(draft, list):
        return errors + draft
    if errors:
        return errors
    return EntryOptions(
        draft=replace(draft, topic=title, instructions=brief),
        summary=truncate_meta_description(form.get('summary', '')),
        tags=tags_to_csv(form.get('tags', '').split(',')),
        blog_name=_one_line(form.get('blog_name', ''))[:SITE_NAME_MAX],
        blog_description=truncate_meta_description(form.get('blog_description', '')),
        blog_prompt=prompt,
        other_titles=tuple(
            ' '.join(other.split())[:TITLE_MAX] for other in other_titles[:ENTRIES_MAX] if other.strip()
        ),
    )


def build_entry_request(options: EntryOptions) -> TextRequest:
    """Borrador de una entrada con el contexto del blog al que pertenece."""
    parts: list[str] = []
    blog = [line for line in (
        f'Nombre: {options.blog_name}' if options.blog_name else '',
        f'Descripción: {options.blog_description}' if options.blog_description else '',
    ) if line]
    if blog:
        parts.append('Blog:\n' + '\n'.join(blog))
    if options.blog_prompt:
        parts.append(f'Encargo general del autor para todo el blog:\n{options.blog_prompt}')
    if options.other_titles:
        titles = '\n'.join(f'- {title}' for title in options.other_titles)
        parts.append(f'Otras entradas previstas (no desarrolles aquí sus temas):\n{titles}')
    draft = build_draft_request(options.draft)
    parts.append(
        'Escribe ahora solo esta entrada. Usa su tema, tal cual, como título.\n\n' + draft.prompt
    )
    return TextRequest(
        system=BLOG_ENTRY_SYSTEM, prompt='\n\n'.join(parts), operation_name='blog_entry'
    )
