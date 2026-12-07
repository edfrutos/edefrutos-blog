"""Borradores de entradas con IA: formulario, prompt, título y eventos SSE.

Sin dependencias de Flask: lo usa ``views/admin.py`` y se prueba aislado.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from utils.ai.base import AIInvalidOutputError, TextRequest

Tone = Literal['neutro', 'cercano', 'tecnico', 'divulgativo']
Length = Literal['corta', 'media', 'larga']

TONES: dict[Tone, str] = {
    'neutro': 'Neutro',
    'cercano': 'Cercano',
    'tecnico': 'Técnico',
    'divulgativo': 'Divulgativo',
}
LENGTHS: dict[Length, str] = {
    'corta': 'Corta (≈ 400 palabras)',
    'media': 'Media (≈ 800 palabras)',
    'larga': 'Larga (≈ 1500 palabras)',
}
_LENGTH_WORDS: dict[Length, int] = {'corta': 400, 'media': 800, 'larga': 1500}
_TONE_PROMPT: dict[Tone, str] = {
    'neutro': 'neutro e informativo',
    'cercano': 'cercano, en segunda persona, sin perder rigor',
    'tecnico': 'técnico y preciso, para lectores con experiencia',
    'divulgativo': 'divulgativo, que explique los conceptos sin dar nada por sabido',
}

TOPIC_MAX = 300
AUDIENCE_MAX = 200
INSTRUCTIONS_MAX = 2000
TITLE_MAX = 200  # Post.title es String(200)

DRAFT_SYSTEM = (
    'Eres el editor de un blog técnico personal escrito en español de España. '
    'Escribes artículos claros y bien estructurados en Markdown.\n\n'
    'Responde solo con el artículo, sin preámbulos ni comentarios sobre lo que vas a hacer '
    'o has hecho. La primera línea es el título como encabezado de nivel 1 ("# Título"); '
    'después, el cuerpo con subtítulos "##", párrafos, listas y bloques de código cuando '
    'ayuden. No inventes enlaces, cifras, citas ni datos concretos que el lector no pueda '
    'verificar: si algo depende de una versión o de un dato, dilo en términos generales. '
    'El texto es un borrador que una persona revisará antes de publicarlo.'
)


@dataclass(frozen=True)
class DraftOptions:
    """Parámetros del borrador ya validados."""

    topic: str
    tone: Tone = 'neutro'
    length: Length = 'media'
    audience: str = ''
    instructions: str = ''


def _tone(value: str) -> Tone | None:
    for tone in TONES:
        if tone == value:
            return tone
    return None


def _length(value: str) -> Length | None:
    for length in LENGTHS:
        if length == value:
            return length
    return None


def parse_draft_form(form: Mapping[str, str]) -> DraftOptions | list[str]:
    """Valida el formulario; devuelve las opciones o la lista de errores para el admin."""
    topic = form.get('topic', '').strip()
    audience = form.get('audience', '').strip()
    instructions = form.get('instructions', '').strip()
    tone = _tone(form.get('tone', '').strip() or 'neutro')
    length = _length(form.get('length', '').strip() or 'media')

    errors: list[str] = []
    if not topic:
        errors.append('El tema es obligatorio.')
    elif len(topic) > TOPIC_MAX:
        errors.append(f'El tema no puede superar {TOPIC_MAX} caracteres.')
    if len(audience) > AUDIENCE_MAX:
        errors.append(f'El público no puede superar {AUDIENCE_MAX} caracteres.')
    if len(instructions) > INSTRUCTIONS_MAX:
        errors.append(f'Las instrucciones no pueden superar {INSTRUCTIONS_MAX} caracteres.')
    if tone is None:
        errors.append('El tono elegido no es válido.')
    if length is None:
        errors.append('La extensión elegida no es válida.')
    if errors or tone is None or length is None:
        return errors

    return DraftOptions(
        topic=topic, tone=tone, length=length, audience=audience, instructions=instructions
    )


def build_draft_request(options: DraftOptions) -> TextRequest:
    """Petición de texto largo para el proveedor de IA."""
    parts = [
        f'Tema del artículo:\n{options.topic}',
        f'Tono: {_TONE_PROMPT[options.tone]}.',
        f'Extensión orientativa: unas {_LENGTH_WORDS[options.length]} palabras.',
    ]
    if options.audience:
        parts.append(f'Público al que se dirige:\n{options.audience}')
    if options.instructions:
        parts.append(f'Instrucciones adicionales del autor:\n{options.instructions}')
    return TextRequest(system=DRAFT_SYSTEM, prompt='\n\n'.join(parts), operation_name='draft')


def split_draft(markdown: str, fallback_title: str) -> tuple[str, str]:
    """Separa el título ("# ...", primera línea con texto) del cuerpo del borrador.

    Sin encabezado de nivel 1 al principio, el título es ``fallback_title``.
    Lanza ``AIInvalidOutputError`` si no queda cuerpo.
    """
    text = markdown.strip()
    title = fallback_title.strip()
    first_line, _, rest = text.partition('\n')
    if first_line.startswith('# '):
        heading = first_line[2:].strip().strip('#').strip()
        if heading:
            title = heading
        text = rest.strip()
    if not text:
        raise AIInvalidOutputError('La IA no ha devuelto el cuerpo del artículo. Inténtalo de nuevo.')
    return title[:TITLE_MAX].strip(), text


def sse_event(name: str, data: Mapping[str, object]) -> str:
    """Evento Server-Sent Events con datos JSON en una sola línea ``data:``."""
    payload = json.dumps(data, ensure_ascii=False)
    return f'event: {name}\ndata: {payload}\n\n'
