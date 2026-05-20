"""Formulario público de contacto con honeypot anti-spam."""
from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length


class ContactForm(FlaskForm):
    """Formulario de contacto: nombre, email, asunto, mensaje + honeypot."""

    name = StringField(
        'Nombre',
        validators=[
            DataRequired(message='El nombre es obligatorio'),
            Length(min=2, max=100, message='El nombre debe tener entre 2 y 100 caracteres'),
        ],
    )
    email = EmailField(
        'Email',
        validators=[
            DataRequired(message='El email es obligatorio'),
            Email(message='Email inválido'),
        ],
    )
    subject = StringField(
        'Asunto',
        validators=[
            DataRequired(message='El asunto es obligatorio'),
            Length(min=3, max=200, message='El asunto debe tener entre 3 y 200 caracteres'),
        ],
    )
    message = TextAreaField(
        'Mensaje',
        validators=[
            DataRequired(message='El mensaje es obligatorio'),
            Length(min=10, max=5000, message='El mensaje debe tener entre 10 y 5000 caracteres'),
        ],
    )
    website = StringField('Website')
