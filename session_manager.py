from datetime import datetime, timedelta
from flask import session, request, redirect, url_for, flash
from functools import wraps

class SessionManager:
    """Gestiona las sesiones con tiempo de expiraci��n"""
    
    @staticmethod
    def set_session_timeout(minutes=30):
        """Establece el tiempo de expiraci��n de la sesi��n"""
        session['session_timeout'] = minutes
        session['last_activity'] = datetime.now().isoformat()
    
    @staticmethod
    def update_last_activity():
        """Actualiza la ��ltima actividad del usuario"""
        if 'user_id' in session:
            session['last_activity'] = datetime.now().isoformat()
    
    @staticmethod
    def is_session_expired():
        """Verifica si la sesi��n ha expirado"""
        if 'user_id' not in session:
            return True
            
        if 'last_activity' not in session:
            return True
            
        try:
            last_activity = datetime.fromisoformat(session['last_activity'])
            timeout_minutes = session.get('session_timeout', 30)  # 30 minutos por defecto
            expiry_time = last_activity + timedelta(minutes=timeout_minutes)
            
            return datetime.now() > expiry_time
        except:
            return True
    
    @staticmethod
    def get_remaining_time():
        """Obtiene el tiempo restante de la sesi��n en minutos"""
        if 'user_id' not in session or 'last_activity' not in session:
            return 0
            
        try:
            last_activity = datetime.fromisoformat(session['last_activity'])
            timeout_minutes = session.get('session_timeout', 30)
            expiry_time = last_activity + timedelta(minutes=timeout_minutes)
            remaining = expiry_time - datetime.now()
            
            return max(0, int(remaining.total_seconds() / 60))
        except:
            return 0
    
    @staticmethod
    def clear_expired_session():
        """Limpia una sesi��n expirada"""
        session.clear()
        flash('Tu sesi��n ha expirado. Por favor, inicia sesi��n nuevamente.', 'warning')

def session_required(f):
    """Decorador que verifica si la sesi��n es v��lida y no ha expirado"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Verificar si la sesi��n ha expirado
        if SessionManager.is_session_expired():
            SessionManager.clear_expired_session()
            return redirect(url_for('login'))
        
        # Actualizar ��ltima actividad
        SessionManager.update_last_activity()
        
        return f(*args, **kwargs)
    return decorated_function

def auto_logout_middleware():
    """Middleware para verificar automaticamente las sesiones"""
    # Excluir rutas que no requieren verificacion de sesión
    excluded_endpoints = ['login', 'static', None]
    
    if request.endpoint not in excluded_endpoints:
        # Solo verificar si hay una sesión activa
        if 'user_id' in session:
            if SessionManager.is_session_expired():
                SessionManager.clear_expired_session()
                return redirect(url_for('login'))
            else:
                # Actualizar actividad si la sesión es válida
                SessionManager.update_last_activity()
