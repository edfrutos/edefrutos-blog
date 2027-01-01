import os
import uuid
from datetime import datetime, timezone

from typing import Any, cast

from werkzeug.datastructures import FileStorage
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask.typing import ResponseReturnValue
from models import db
from models.user import User
from utils.mail import send_approval_pending_email, send_reset_email
from utils.url_safe import is_safe_redirect_target

auth_bp = Blueprint('auth', __name__)


def _app_cfg() -> dict[str, Any]:
    return cast(dict[str, Any], current_app.config)


def _cfg_str(key: str) -> str:
    return str(_app_cfg()[key])


def _current_user() -> User:
    return cast(User, current_user)


# ── Login / Logout ───────────────────────────────────────────────────────────

@auth_bp.route('/login', methods=['GET', 'POST'])
def login() -> ResponseReturnValue:
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = cast(
            User | None,
            User.query.filter((User.username == username) | (User.email == username)).first(),
        )

        if not user or not user.check_password(password):
            flash('Usuario/email o contraseña incorrectos.', 'error')
            return render_template('auth/login.html')

        if not user.is_approved:
            flash('Tu cuenta está pendiente de aprobación por un administrador.', 'warning')
            return render_template('auth/login.html')

        if not user.is_active:
            flash('Tu cuenta ha sido desactivada. Contacta con el administrador.', 'error')
            return render_template('auth/login.html')

        login_user(user, remember=remember)
        # Actualizar last_login
        user.last_login = datetime.now(timezone.utc)
        db.session.commit()

        raw_next = request.form.get('next') or request.args.get('next')
        safe_target = is_safe_redirect_target(raw_next)
        flash(f'Bienvenido, {user.full_name}', 'success')
        return redirect(safe_target or url_for('main.blog'))

    safe_next = is_safe_redirect_target(request.args.get('next'))
    return render_template('auth/login.html', safe_next=safe_next)


@auth_bp.route('/logout')
@login_required
def logout() -> ResponseReturnValue:
    logout_user()
    flash('Sesión cerrada correctamente.', 'success')
    return redirect(url_for('main.blog'))


# ── Registro ─────────────────────────────────────────────────────────────────

@auth_bp.route('/register', methods=['GET', 'POST'])
def register() -> ResponseReturnValue:
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if not _app_cfg()['REGISTRATION_ENABLED']:
        flash('El registro está cerrado. Para leer el blog no hace falta una cuenta.', 'info')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()

        # Validaciones
        errors: list[str] = []
        if not username or len(username) < 3:
            errors.append('El nombre de usuario debe tener al menos 3 caracteres.')
        if not email or '@' not in email:
            errors.append('Introduce un email válido.')
        if not password or len(password) < 8:
            errors.append('La contraseña debe tener al menos 8 caracteres.')
        if password != password2:
            errors.append('Las contraseñas no coinciden.')
        if User.query.filter_by(username=username).first():
            errors.append('Ese nombre de usuario ya está en uso.')
        if User.query.filter_by(email=email).first():
            errors.append('Ese email ya está registrado.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('auth/register.html',
                                   form_data=request.form)

        # Crear usuario pendiente de aprobación
        user = User.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name or None,
            last_name=last_name or None,
            is_approved=False,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()

        # Notificar a los admins
        try:
            send_approval_pending_email(user)
        except Exception:
            pass  # No bloquear el registro si el email falla

        return redirect(url_for('auth.pending'))

    return render_template('auth/register.html', form_data={})


@auth_bp.route('/pending')
def pending() -> ResponseReturnValue:
    return render_template('auth/pending.html')


# ── Recuperación de contraseña ───────────────────────────────────────────────

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password() -> ResponseReturnValue:
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        user = cast(User | None, User.query.filter_by(email=email).first())

        # Siempre mostrar el mismo mensaje para no revelar si el email existe
        flash('Si ese email está registrado, recibirás un enlace de recuperación en breve.', 'info')

        if user and user.is_approved and user.is_active:
            # Token en BD + envío SMTP en hilo (no bloquea la petición)
            send_reset_email(user)

        return redirect(url_for('auth.forgot_password'))

    return render_template('auth/forgot_password.html')


def _save_avatar(file: FileStorage) -> str:
    """Valida, redimensiona y guarda el avatar. Devuelve la ruta relativa o lanza ValueError."""
    from PIL import Image
    import io

    allowed = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
    filename = file.filename or ''
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if ext not in allowed:
        raise ValueError(f'Formato no permitido. Usa: {", ".join(sorted(allowed))}')

    # Validar tamaño (2 MB)
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size > 2 * 1024 * 1024:
        raise ValueError('La imagen es demasiado grande (máx 2 MB).')

    # Validar y redimensionar con Pillow
    try:
        file.seek(0)
        raw_bytes = file.read()
        img = Image.open(io.BytesIO(raw_bytes))
        img.verify()
        img = Image.open(io.BytesIO(raw_bytes))
    except Exception:
        raise ValueError('El fichero no es una imagen válida.')

    # Convertir a RGB (por si es RGBA/P) y redimensionar a máx 400×400
    img = img.convert('RGB')
    img.thumbnail((400, 400), Image.Resampling.LANCZOS)

    # Guardar siempre como JPEG
    avatar_dir = os.path.join(_cfg_str('UPLOAD_FOLDER'), 'avatars')
    os.makedirs(avatar_dir, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.jpg"
    filepath = os.path.join(avatar_dir, filename)

    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=88, optimize=True)
    buf.seek(0)
    with open(filepath, 'wb') as f:
        f.write(buf.read())

    return f'uploads/avatars/{filename}'


def _delete_avatar_file(avatar_path: str | None) -> None:
    """Elimina el fichero de avatar del disco si existe."""
    if avatar_path:
        full = os.path.join(current_app.root_path, 'static', avatar_path)
        if os.path.isfile(full):
            os.remove(full)


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile() -> ResponseReturnValue:
    """Permite al usuario conectado editar sus datos, contraseña y avatar."""
    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name  = request.form.get('last_name', '').strip()
        email      = request.form.get('email', '').strip().lower()
        password   = request.form.get('password', '')
        password2  = request.form.get('password2', '')
        avatar_file = request.files.get('avatar')

        errors: list[str] = []
        if not email or '@' not in email:
            errors.append('Introduce un email válido.')

        me = _current_user()
        existing = cast(User | None, User.query.filter_by(email=email).first())
        if existing and existing.id != me.id:
            errors.append('Ese email ya está en uso por otra cuenta.')

        change_password = bool(password or password2)
        if change_password:
            if len(password) < 8:
                errors.append('La nueva contraseña debe tener al menos 8 caracteres.')
            if password != password2:
                errors.append('Las contraseñas no coinciden.')

        # Procesar avatar si se subió uno
        new_avatar_path = None
        if avatar_file and avatar_file.filename:
            try:
                new_avatar_path = _save_avatar(avatar_file)
            except ValueError as e:
                errors.append(str(e))

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('auth/profile.html')

        me.first_name = first_name or None
        me.last_name  = last_name or None
        me.email      = email
        if change_password:
            me.set_password(password)
        if new_avatar_path:
            _delete_avatar_file(me.avatar)  # borrar el anterior
            me.avatar = new_avatar_path

        db.session.commit()
        flash('Perfil actualizado correctamente.', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html')


@auth_bp.route('/profile/delete-avatar', methods=['POST'])
@login_required
def profile_delete_avatar() -> ResponseReturnValue:
    """Elimina el avatar del usuario y vuelve a la inicial."""
    me = _current_user()
    if me.avatar:
        _delete_avatar_file(me.avatar)
        me.avatar = None
        db.session.commit()
        flash('Foto de perfil eliminada.', 'success')
    return redirect(url_for('auth.profile'))


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token: str) -> ResponseReturnValue:
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    # Buscar usuario por token
    user = cast(User | None, User.query.filter_by(reset_token=token).first())

    if not user or not user.verify_reset_token(token):
        flash('El enlace de recuperación no es válido o ha expirado.', 'error')
        return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')

        if not password or len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return render_template('auth/reset_password.html', token=token)

        if password != password2:
            flash('Las contraseñas no coinciden.', 'error')
            return render_template('auth/reset_password.html', token=token)

        user.set_password(password)
        user.clear_reset_token()
        db.session.commit()

        flash('Contraseña actualizada correctamente. Ya puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/reset_password.html', token=token)
