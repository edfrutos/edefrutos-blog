"""Fechas en español, sin depender del locale del sistema."""

from __future__ import annotations

from datetime import datetime

from flask import Flask, render_template_string

from utils.date_helpers import long_date, month_year, short_date

DATE = datetime(2026, 12, 5, 10, 30)


def test_formats() -> None:
    assert long_date(DATE) == '5 de diciembre de 2026'
    assert short_date(DATE) == '5 dic 2026'
    assert month_year(DATE) == 'diciembre de 2026'
    assert [short_date(datetime(2026, m, 1)) for m in (1, 9)] == ['1 ene 2026', '1 sept 2026']


def test_empty_date() -> None:
    assert (long_date(None), short_date(None), month_year(None)) == ('', '', '')


def test_registered_as_filters(app: Flask) -> None:
    with app.test_request_context():
        html = render_template_string('{{ d | long_date }}/{{ d | short_date }}/{{ d | month_year }}', d=DATE)
    assert html == '5 de diciembre de 2026/5 dic 2026/diciembre de 2026'
