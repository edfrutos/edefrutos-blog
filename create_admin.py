#!/usr/bin/env python3
"""
Script interactivo para crear un usuario administrador.
Uso: python create_admin.py
"""
import sys
import os
import getpass

# Asegurar que el directorio del proyecto está en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv(override=True)

from app import create_app
from models import db
from models.user import User


def prompt(label: str, required: bool = True, default: str = '') -> str:
    """Pide un valor por teclado con validación básica."""
    while True:
        hint = f' [{default}]' if default else ''
        value = input(f'  {label}{hint}: ').strip()
        if not value and default:
            return default
        if not value and required:
            print(f'    ⚠️  Este campo es obligatorio.')
            continue
        return value


def prompt_password(label: str) -> str:
    """Pide contraseña oculta con confirmación."""
    while True:
        pwd = getpass.getpass(f'  {label} (mín. 8 caracteres): ')
        if len(pwd) < 8:
            print('    ⚠️  La contraseña debe tener al menos 8 caracteres.')
            continue
        pwd2 = getpass.getpass('  Confirmar contraseña: ')
        if pwd != pwd2:
            print('    ⚠️  Las contraseñas no coinciden. Inténtalo de nuevo.')
            continue
        return pwd


def main():
    print()
    print('╔══════════════════════════════════════╗')
    print('║   Crear usuario administrador        ║')
    print('╚══════════════════════════════════════╝')
    print()

    app = create_app()

    with app.app_context():
        print('── Datos del administrador ─────────────')
        username = prompt('Usuario')
        email    = prompt('Email')
        password = prompt_password('Contraseña')

        print()
        first_name = prompt('Nombre (opcional)', required=False)
        last_name  = prompt('Apellidos (opcional)', required=False)

        # Validaciones
        errors = []
        if len(username) < 3:
            errors.append('El usuario debe tener al menos 3 caracteres.')
        if '@' not in email:
            errors.append('El email no parece válido.')
        if User.query.filter_by(username=username).first():
            errors.append(f'El usuario "{username}" ya existe.')
        if User.query.filter_by(email=email).first():
            errors.append(f'El email "{email}" ya está registrado.')

        if errors:
            print()
            print('❌ No se puede crear el usuario:')
            for e in errors:
                print(f'   • {e}')
            sys.exit(1)

        # Confirmación
        print()
        print('── Resumen ─────────────────────────────')
        print(f'   Usuario  : {username}')
        print(f'   Email    : {email}')
        if first_name or last_name:
            print(f'   Nombre   : {first_name} {last_name}'.strip())
        print(f'   Rol      : Administrador')
        print()

        confirm = input('¿Crear este administrador? [s/N]: ').strip().lower()
        if confirm not in ('s', 'si', 'sí', 'y', 'yes'):
            print('Operación cancelada.')
            sys.exit(0)

        # Crear usuario
        admin = User.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name or None,
            last_name=last_name or None,
            is_admin=True,
            is_approved=True,
            is_active=True,
        )
        db.session.add(admin)
        db.session.commit()

        print()
        print(f'✅ Administrador "{username}" creado correctamente.')
        print(f'   Puedes iniciar sesión en http://localhost:5003/auth/login')
        print()


if __name__ == '__main__':
    main()
