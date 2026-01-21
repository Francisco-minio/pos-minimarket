from functools import wraps
from flask import session, redirect, url_for, flash
from flask_login import current_user

def login_required(f):
    '''Decorador para requerir inicio de sesi��n'''
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Por favor inicia sesi��n para acceder a esta p��gina', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    '''Decorador para requerir roles espec��ficos'''
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Por favor inicia sesi��n para acceder a esta p��gina', 'error')
                return redirect(url_for('login'))

            user_role = session.get('user_role')
            if user_role not in roles:
                flash('No tienes permisos para acceder a esta p��gina', 'error')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    '''Solo administradores'''
    return role_required('admin')(f)

def cajero_required(f):
    '''Solo cajeros'''
    return role_required('cajero')(f)

def gestor_inventario_required(f):
    '''Solo gestores de inventario'''
    return role_required('gestor_inventario')(f)

def cajero_o_admin_required(f):
    '''Cajeros o administradores'''
    return role_required('cajero', 'admin')(f)

def gestor_o_admin_required(f):
    '''Gestores de inventario o administradores'''
    return role_required('gestor_inventario', 'admin')(f)

def any_role_required(f):
    '''Cualquier rol (usuario autenticado)'''
    return login_required(f)
