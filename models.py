from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from timezone_utils import now_chile

# Instancia global de SQLAlchemy
db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(80), unique=True, nullable=False)
    contrasena = db.Column(db.String(120), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default="cajero")
    fecha_creacion = db.Column(db.DateTime, default=now_chile)
    
    def set_password(self, password):
        self.contrasena = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.contrasena, password)

class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    codigo_barra = db.Column(db.String(50), unique=True, nullable=False)
    nombre = db.Column(db.String(200), nullable=False)
    precio = db.Column(db.Integer, nullable=False)  # Solo enteros
    cantidad = db.Column(db.Integer, default=0)
    stock_minimo = db.Column(db.Integer, default=0)
    sin_control_stock = db.Column(db.Boolean, default=False)  # True para productos a granel
    fecha_creacion = db.Column(db.DateTime, default=now_chile)
    
    def __repr__(self):
        return f"<Producto {self.nombre}>"

class Venta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    total = db.Column(db.Integer, nullable=False)  # Solo enteros
    id_cajero = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha_venta = db.Column(db.DateTime, default=now_chile)
    tipo_pago = db.Column(db.String(20), nullable=False, default="efectivo")  # efectivo, tarjeta
    
    # Relaciones
    cajero = db.relationship("Usuario", backref="ventas")
    detalles = db.relationship("DetalleVenta", backref="venta", lazy=True)
    pagos = db.relationship("Pago", backref="venta", lazy=True)
    
    def __repr__(self):
        return f"<Venta {self.id}>"

class DetalleVenta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_venta = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=False)
    codigo_barra = db.Column(db.String(50), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Integer, nullable=False)  # Solo enteros
    descripcion = db.Column(db.String(200), nullable=False)
    
    def __repr__(self):
        return f"<DetalleVenta {self.id}>"

class CajaDiaria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False)
    monto_inicial = db.Column(db.Integer, nullable=False, default=0)  # Solo enteros
    monto_final = db.Column(db.Integer, nullable=True)  # Solo enteros
    total_ventas = db.Column(db.Integer, default=0)  # Solo enteros
    total_transacciones = db.Column(db.Integer, default=0)
    
    # Desglose por tipo de pago
    total_efectivo = db.Column(db.Integer, default=0)  # Total ventas en efectivo
    total_tarjeta = db.Column(db.Integer, default=0)  # Total ventas con tarjeta
    
    id_cajero_apertura = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    id_cajero_cierre = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=True)
    fecha_apertura = db.Column(db.DateTime, default=now_chile)
    fecha_cierre = db.Column(db.DateTime, nullable=True)
    estado = db.Column(db.String(20), default="abierta")  # abierta, cerrada
    observaciones_apertura = db.Column(db.Text, nullable=True)
    observaciones_cierre = db.Column(db.Text, nullable=True)
    
    # Campos de seguridad y auditoría (como caja de supermercado)
    diferencia_cierre = db.Column(db.Integer, default=0)  # Diferencia entre monto esperado y real
    monto_esperado = db.Column(db.Integer, nullable=True)  # Monto que debería haber
    tiempo_turno_minutos = db.Column(db.Integer, nullable=True)  # Duración del turno en minutos
    requiere_autorizacion = db.Column(db.Boolean, default=False)  # Si requiere autorización de supervisor
    autorizado_por = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=True)  # Usuario que autorizó
    fecha_autorizacion = db.Column(db.DateTime, nullable=True)
    motivo_autorizacion = db.Column(db.Text, nullable=True)
    
    # Conteo de efectivo (opcional, para auditoría)
    conteo_billetes = db.Column(db.JSON, nullable=True)  # {10000: 10, 5000: 20, ...}
    conteo_monedas = db.Column(db.JSON, nullable=True)  # {1000: 50, 500: 100, ...}
    
    # Relaciones
    cajero_apertura = db.relationship("Usuario", foreign_keys=[id_cajero_apertura], backref="cajas_abiertas")
    cajero_cierre = db.relationship("Usuario", foreign_keys=[id_cajero_cierre], backref="cajas_cerradas")
    autorizador = db.relationship("Usuario", foreign_keys=[autorizado_por], backref="cajas_autorizadas")
    
    def calcular_tiempo_turno(self):
        """Calcular tiempo del turno en minutos"""
        if self.fecha_cierre and self.fecha_apertura:
            delta = self.fecha_cierre - self.fecha_apertura
            return int(delta.total_seconds() / 60)
        elif self.fecha_apertura:
            delta = now_chile() - self.fecha_apertura
            return int(delta.total_seconds() / 60)
        return 0
    
    def calcular_monto_esperado(self):
        """Calcular monto esperado en caja"""
        return self.monto_inicial + self.total_ventas
    
    def calcular_diferencia(self):
        """Calcular diferencia entre monto real y esperado"""
        if self.monto_final is not None:
            return self.monto_final - self.calcular_monto_esperado()
        return 0
    
    def requiere_autorizacion_cierre(self, diferencia_maxima=5000):
        """Verificar si el cierre requiere autorización"""
        diferencia = abs(self.calcular_diferencia())
        return diferencia > diferencia_maxima
    
    def __repr__(self):
        return f"<CajaDiaria {self.fecha} - {self.estado}>"

class MovimientoCaja(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_caja_diaria = db.Column(db.Integer, db.ForeignKey("caja_diaria.id"), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # venta, ingreso, egreso, ajuste
    monto = db.Column(db.Integer, nullable=False)  # Solo enteros
    descripcion = db.Column(db.String(500), nullable=False)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha_movimiento = db.Column(db.DateTime, default=now_chile)
    id_venta = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=True)  # Si es una venta
    
    # Relaciones
    caja_diaria = db.relationship("CajaDiaria", backref="movimientos")
    usuario = db.relationship("Usuario", backref="movimientos_caja")
    venta = db.relationship("Venta", backref="movimiento_caja")
    
    def __repr__(self):
        return f"<MovimientoCaja {self.tipo} - ${self.monto}>"

class Pago(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=False)
    medio = db.Column(db.String(20), nullable=False)  # efectivo, debito, credito
    monto = db.Column(db.Integer, nullable=False, default=0)  # Solo enteros
    referencia = db.Column(db.String(100))  # voucher, últimos 4 dígitos, etc.
    created_at = db.Column(db.DateTime, default=now_chile)

class MovimientoInventario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("producto.id"), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # entrada, salida, ajuste
    cantidad = db.Column(db.Integer, nullable=False)
    referencia = db.Column(db.String(200))
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=now_chile)

class AuditoriaEvento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"))
    accion = db.Column(db.String(50), nullable=False)  # CREAR_VENTA, CERRAR_CAJA, AJUSTE_STOCK, etc.
    entidad = db.Column(db.String(50))  # Venta, Producto, CajaDiaria, etc.
    entidad_id = db.Column(db.Integer)
    payload = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=now_chile)
