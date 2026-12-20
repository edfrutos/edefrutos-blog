"""Asistente del editor: reescribir, resumir, corregir y proponer metadatos.

Lo usa ``views/admin.py``. Nada se guarda aquí: las propuestas vuelven al
navegador y el autor decide si las acepta.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from utils.ai.base import AIInvalidOutputError, StructuredRequest, TextRequest
from utils.seo_helpers import truncate_meta_description

AssistAction = Literal['rewrite', 'summarize', 'correct']

ASSIST_ACTIONS: dict[AssistAction, str] = {
    'rewrite': 'Reescribir',
    'summarize': 'Resumir',
    'correct': 'Corregir',
}

ASSIST_TEXT_MAX = 20_000
METADATA_CONTENT_MAX = 50_000   # lo que acepta el formulario
METADATA_PROMPT_CHARS = 20_000  # lo que se envía al modelo
TITLE_MAX = 200                 # Post.title es String(200)
TAG_MAX_LENGTH = 40
TAGS_MAX = 6

ASSIST_SYSTEM = (
    'Eres el editor de un blog técnico personal escrito en español de España. '
    'Recibes un fragmento de un artículo en Markdown y una tarea.\n\n'
    'Responde solo con el texto resultante en Markdown: sin preámbulos, sin comentarios '
    'sobre los cambios y sin envolver la respuesta en un bloque de código. Conserva los '
    'enlaces, las imágenes (incluidas clases como "{.left}"), los bloques de código y el '
    'formato Markdown. No inventes datos, cifras ni enlaces.'
)

_ACTION_PROMPT: dict[AssistAction, str] = {
    'rewrite': (
        'Reescribe el texto para que sea más claro y fluido. Mantén toda la información, '
        'el tono del autor y una extensión parecida.'
    ),
    'summarize': (
        'Resume el texto en aproximadamente una cuarta parte de su extensión, sin añadir '
        'información que no esté en el original.'
    ),
    'correct': (
        'Corrige solo la ortografía, la gramática y la puntuación. No cambies el estilo, el '
        'vocabulario ni el contenido. Si no hay nada que corregir, devuelve el texto igual.'
    ),
}

METADATA_SYSTEM = (
    'Eres el editor de un blog técnico personal escrito en español de España. '
    'A partir de un artículo en Markdown propones sus metadatos:\n'
    '- title: título atractivo y concreto de como mucho 70 caracteres, sin clickbait.\n'
    '- meta_description: una sola frase de 120 a 155 caracteres que resuma el artículo '
    'para los buscadores, sin comillas.\n'
    '- tags: de 3 a 6 etiquetas cortas en minúsculas (temas o tecnologías del artículo).\n'
    'No inventes nada que no esté en el artículo.'
)


# ── Reescribir / resumir / corregir (GEN-02) ─────────────────────────────────

@dataclass(frozen=True)
class AssistOptions:
    """Petición del asistente ya validada."""

    action: AssistAction
    text: str


def _action(value: str) -> AssistAction | None:
    for action in ASSIST_ACTIONS:
        if action == value:
            return action
    return None


def parse_assist_form(form: Mapping[str, str]) -> AssistOptions | list[str]:
    """Valida acción y texto; devuelve las opciones o la lista de errores."""
    action = _action(form.get('action', '').strip())
    text = form.get('text', '')

    errors: list[str] = []
    if action is None:
        errors.append('La acción elegida no es válida.')
    if not text.strip():
        errors.append('No hay texto sobre el que trabajar.')
    elif len(text) > ASSIST_TEXT_MAX:
        limit = format(ASSIST_TEXT_MAX, ',').replace(',', '.')
        errors.append(
            f'El texto no puede superar {limit} caracteres. Selecciona un fragmento más corto.'
        )
    if errors or action is None:
        return errors
    return AssistOptions(action=action, text=text)


def build_assist_request(options: AssistOptions) -> TextRequest:
    """Petición de texto en streaming para la acción elegida."""
    prompt = (
        f'Tarea: {_ACTION_PROMPT[options.action]}\n\n'
        f'Texto:\n<texto>\n{options.text}\n</texto>'
    )
    return TextRequest(
        system=ASSIST_SYSTEM, prompt=prompt, operation_name=f'assist_{options.action}'
    )


_FENCE_RE = re.compile(r'\A```[\w-]*[ \t]*\n(?P<body>.*)\n```\Z', re.DOTALL)


def clean_assist_output(text: str) -> str:
    """Texto final de la propuesta: sin espacios sobrantes ni una valla que lo envuelva entero.

    Lanza ``AIInvalidOutputError`` si no queda texto.
    """
    cleaned = text.strip()
    match = _FENCE_RE.match(cleaned)
    if match and '```' not in match.group('body'):
        cleaned = match.group('body').strip()
    if not cleaned:
        raise AIInvalidOutputError('La IA no ha devuelto ningún texto. Inténtalo de nuevo.')
    return cleaned


# ── Proponer metadatos (GEN-03) ──────────────────────────────────────────────

class PostMetadata(BaseModel):
    """Respuesta estructurada del modelo (sin normalizar)."""

    title: str
    meta_description: str
    tags: list[str]


@dataclass(frozen=True)
class MetadataInput:
    """Título actual y contenido del artículo, ya validados."""

    title: str
    content: str


@dataclass(frozen=True)
class MetadataSuggestion:
    """Sugerencias listas para los campos del formulario."""

    title: str
    meta_description: str
    tags: list[str]

    @property
    def tags_csv(self) -> str:
        return ', '.join(self.tags)


def parse_metadata_form(form: Mapping[str, str]) -> MetadataInput | list[str]:
    """Valida el título (opcional) y el contenido del artículo."""
    title = form.get('title', '').strip()
    content = form.get('content', '').strip()

    errors: list[str] = []
    if len(title) > TITLE_MAX:
        errors.append(f'El título no puede superar {TITLE_MAX} caracteres.')
    if not content:
        errors.append('Escribe el contenido antes de pedir metadatos.')
    elif len(content) > METADATA_CONTENT_MAX:
        errors.append('El contenido es demasiado largo para proponer metadatos.')
    if errors:
        return errors
    return MetadataInput(title=title, content=content)


def build_metadata_request(data: MetadataInput) -> StructuredRequest[PostMetadata]:
    """Petición estructurada de título, meta description y etiquetas."""
    parts: list[str] = []
    if data.title:
        parts.append(f'Título actual:\n{data.title}')
    parts.append(f'Artículo:\n<articulo>\n{data.content[:METADATA_PROMPT_CHARS]}\n</articulo>')
    return StructuredRequest(
        system=METADATA_SYSTEM,
        prompt='\n\n'.join(parts),
        operation_name='metadata',
        output_model=PostMetadata,
    )


def _normalize_tag(tag: str) -> str:
    cleaned = ' '.join(tag.replace(',', ' ').split()).strip(' #.').lower()
    return cleaned[:TAG_MAX_LENGTH].strip()


def normalize_tags(raw_tags: Sequence[str]) -> list[str]:
    """Etiquetas en minúsculas, sin comas ni repetidas, hasta ``TAGS_MAX``."""
    tags: list[str] = []
    for raw in raw_tags:
        tag = _normalize_tag(raw)
        if tag and tag not in tags:
            tags.append(tag)
        if len(tags) == TAGS_MAX:
            break
    return tags


def normalize_metadata(value: PostMetadata, current_title: str = '') -> MetadataSuggestion:
    """Aplica las reglas del blog: título ≤ 200, meta ≤ 160 y etiquetas limpias."""
    title = ' '.join(value.title.split()).strip('"«» ')[:TITLE_MAX].strip() or current_title
    meta = truncate_meta_description(value.meta_description.strip().strip('"«»'))
    tags = normalize_tags(value.tags)
    if not title and not meta and not tags:
        raise AIInvalidOutputError()
    return MetadataSuggestion(title=title, meta_description=meta, tags=tags)
