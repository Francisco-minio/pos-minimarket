"""
Utilidades para manejo de zona horaria de Chile
"""
from datetime import datetime
import pytz

# Zona horaria de Chile
CHILE_TZ = pytz.timezone('America/Santiago')

def now_chile():
    """
    Retorna la fecha/hora actual en zona horaria de Chile
    """
    return datetime.now(CHILE_TZ)

def to_chile_tz(dt):
    """
    Convierte un datetime UTC a zona horaria de Chile
    """
    if dt is None:
        return None
    
    # Si el datetime es naive (sin timezone), asumimos UTC
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    
    # Convertir a hora de Chile
    return dt.astimezone(CHILE_TZ)

def format_datetime_chile(dt, format_str='%d/%m/%Y %H:%M:%S'):
    """
    Formatea un datetime en zona horaria de Chile
    """
    if dt is None:
        return ""
    
    # Convertir a hora de Chile
    dt_chile = to_chile_tz(dt)
    
    # Formatear
    return dt_chile.strftime(format_str)

def get_today_chile():
    """
    Retorna la fecha actual (solo fecha, sin hora) en Chile
    """
    return now_chile().date()

def start_of_day_chile(date_obj=None):
    """
    Retorna el inicio del día (00:00:00) en zona horaria de Chile
    """
    if date_obj is None:
        date_obj = get_today_chile()
    
    dt = datetime.combine(date_obj, datetime.min.time())
    return CHILE_TZ.localize(dt)

def end_of_day_chile(date_obj=None):
    """
    Retorna el fin del día (23:59:59) en zona horaria de Chile
    """
    if date_obj is None:
        date_obj = get_today_chile()
    
    dt = datetime.combine(date_obj, datetime.max.time())
    return CHILE_TZ.localize(dt)

