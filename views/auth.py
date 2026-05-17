from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User
from utils.mail import send_approval_pending_email, send_reset_email

auth_bp = Blueprint('auth', __name__)


# ── Login / Logout ───────────────────────────────────────────────────────────

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()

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
        from datetime import datetime
        user.last_login = datetime.utcnow()
        db.session.commit()

        next_page = request.args.get('next')
        flash(f'Bienvenido, {user.full_name}', 'success')
        return redirect(next_page or url_for('main.blog'))

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada correctamente.', 'success')
    return redirect(url_for('main.blog'))


# ── Registro ─────────────────────────────────────────────────────────────────

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()

        # Validaciones
        errors = []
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
def pending():
    return render_template('auth/pending.html')


# ── Recuperación de contraseña ───────────────────────────────────────────────

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        user = User.query.filter_by(email=email).first()

        # Siempre mostrar el mismo mensaje para no revelar si el email existe
        flash('Si ese email está registrado, recibirás un enlace de recuperación en breve.', 'info')

        if user and user.is_approved and user.is_active:
            try:
                send_reset_email(user)
            except Exception as e:
                # Loguear pero no revelar el error al usuario
                from flask import current_app
                current_app.logger.error(f"Error enviando reset email: {e}")

        return redirect(url_for('auth.forgot_password'))

    return render_template('auth/forgot_password.html')


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Permite al usuario conectado editar sus datos y cambiar contraseña."""
    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name  = request.form.get('last_name', '').strip()
        email      = request.form.get('email', '').strip().lower()
        password   = request.form.get('password', '')
        password2  = request.form.get('password2', '')

        errors = []
        if not email or '@' not in email:
            errors.append('Introduce un email válido.')

        # Email único excluyendo el propio usuario
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != current_user.id:
            errors.append('Ese email ya está en uso por otra cuenta.')

        # Cambio de contraseña (solo si rellena alguno de los campos)
        change_password = bool(password or password2)
        if change_password:
            if len(password) < 8:
                errors.append('La nueva contraseña debe tener al menos 8 caracteres.')
            if password != password2:
                errors.append('Las contraseñas no coinciden.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('auth/profile.html')

        current_user.first_name = first_name or None
        current_user.last_name  = last_name or None
        current_user.email      = email
        if change_password:
            current_user.set_password(password)

        db.session.commit()
        flash('Perfil actualizado correctamente.', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html')


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('main.blog'))

    # Buscar usuario por token
    user = User.query.filter_by(reset_token=token).first()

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
