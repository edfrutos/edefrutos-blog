"""Fechas en español, sin depender del locale del sistema."""

from __future__ import annotations

from datetime import datetime

from flask import Flask, render_template_string

from utils.date_helpers import long_date, long_datetime, month_year, numeric_date, numeric_datetime, short_date

DATE = datetime(2026, 12, 5, 10, 30)


def test_formats() -> None:
    assert long_date(DATE) == '5 de diciembre de 2026'
    assert short_date(DATE) == '5 dic 2026'
    assert month_year(DATE) == 'diciembre de 2026'
    assert [short_date(datetime(2026, m, 1)) for m in (1, 9)] == ['1 ene 2026', '1 sept 2026']


def test_utc_is_shown_in_blog_time(app: Flask) -> None:
    late = datetime(2026, 7, 31, 22, 30)  # en Madrid ya es 1 de agosto
    assert (long_date(late), short_date(late), month_year(late)) == ('1 de agosto de 2026', '1 ago 2026',
                                                                     'agosto de 2026')
    assert numeric_date(late) == '01/08/2026' and numeric_datetime(late) == '01/08/2026 00:30'
    assert long_datetime(late) == '1 de agosto de 2026 a las 00:30'
    app.config['SITE_TIMEZONE'], saved = 'No/Existe', app.config['SITE_TIMEZONE']
    try:
        with app.app_context():
            assert numeric_datetime(late) == '01/08/2026 00:30'
    finally:
        app.config['SITE_TIMEZONE'] = saved


def test_empty_date() -> None:
    assert (long_date(None), short_date(None), month_year(None)) == ('', '', '')


def test_registered_as_filters(app: Flask) -> None:
    with app.test_request_context():
        html = render_template_string('{{ d | long_date }}/{{ d | short_date }}/{{ d | month_year }}', d=DATE)
    assert html == '5 de diciembre de 2026/5 dic 2026/diciembre de 2026'
