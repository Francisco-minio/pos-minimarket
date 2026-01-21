import os
from datetime import timedelta
import pytz

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or "sqlite:///pos.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración de zona horaria
    TIMEZONE = pytz.timezone('America/Santiago')  # Hora de Chile
    
    # Configuración de sesiones
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)  # 30 minutos de inactividad
    SESSION_COOKIE_SECURE = False  # True en producción con HTTPS
    SESSION_COOKIE_HTTPONLY = True  # Protege contra XSS
    SESSION_COOKIE_SAMESITE = 'Lax'  # Protege contra CSRF
    
    # Configuración adicional de seguridad
    SESSION_TIMEOUT_MINUTES = 30  # Tiempo de expiración personalizado
    AUTO_LOGOUT_WARNING_MINUTES = 5  # Advertencia antes del logout automático
