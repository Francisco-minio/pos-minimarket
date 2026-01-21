from flask import session
from datetime import datetime, timedelta
import json

def is_session_valid():
    """Verificar si la sesi��n actual es v��lida"""
    if 'user_id' not in session:
        return False

    # Verificar si la sesi��n ha expirado
    if 'session_start' in session:
        session_start = datetime.fromisoformat(session['session_start'])
        session_timeout = session.get('session_timeout', 30)  # minutos por defecto

        if datetime.now() - session_start > timedelta(minutes=session_timeout):
            return False

    return True

def create_session(user_id, user_role, timeout_minutes=30):
    """Crear una nueva sesi��n con timestamp"""
    session['user_id'] = user_id
    session['user_role'] = user_role
    session['session_start'] = datetime.now().isoformat()
    session['session_timeout'] = timeout_minutes
    session.permanent = True  # Mantener sesi��n permanente

def update_session_activity():
    """Actualizar la actividad de la sesi��n"""
    if 'session_start' in session:
        session['session_start'] = datetime.now().isoformat()

def clear_session():
    """Limpiar completamente la sesi��n"""
    session.clear()

def get_session_info():
    """Obtener informaci��n de la sesi��n actual"""
    if not is_session_valid():
        return None

    return {
        'user_id': session.get('user_id'),
        'user_role': session.get('user_role'),
        'session_start': session.get('session_start'),
        'session_timeout': session.get('session_timeout', 30)
    }

def get_remaining_time():
    """Obtener tiempo restante de la sesi��n en minutos"""
    if 'session_start' not in session or 'session_timeout' not in session:
        return 0

    session_start = datetime.fromisoformat(session['session_start'])
    timeout_minutes = session.get('session_timeout', 30)
    elapsed = datetime.now() - session_start
    remaining = max(0, timeout_minutes - elapsed.total_seconds() / 60)

    return round(remaining, 1)
