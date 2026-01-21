from flask import Flask, session
from flask_login import LoginManager
from werkzeug.security import generate_password_hash
from config import Config
from models import db, Usuario, Producto, Venta, DetalleVenta, CajaDiaria, MovimientoCaja, Pago
from session_manager import SessionManager, auto_logout_middleware

# Inicializar extensiones
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Inicializar extensiones con la app
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "login"
    login_manager.login_message = "Por favor inicia sesión para acceder a esta página."
    
    # Configurar user_loader para Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))
    
    # Crear tablas
    with app.app_context():
        db.create_all()
        
        # Crear usuario administrador si no existe
        admin_user = Usuario.query.filter_by(usuario="admin").first()
        if not admin_user:
            admin = Usuario(
                usuario="admin",
                contrasena=generate_password_hash("admin123"),
                rol="admin"
            )
            db.session.add(admin)
            db.session.commit()
            print("Usuario administrador creado: admin/admin123")
    
    
    # Configurar middleware de sesiones (temporalmente deshabilitado)
    # @app.before_request
    # def check_session():
    #     return auto_logout_middleware()
    
    # Configurar contexto de sesión para templates
    @app.context_processor
    def inject_session_info():
        context = {}
        if 'user_id' in session:
            # Asegurar que el rol esté disponible en todos los templates
            try:
                user = Usuario.query.get(session.get('user_id'))
                if user:
                    # Actualizar rol en sesión desde BD
                    session['user_role'] = user.rol
                    # También pasarlo como variable de contexto
                    context['user_role'] = user.rol
                    context['current_user_id'] = user.id
            except Exception as e:
                print(f"❌ ERROR en context_processor: {e}")
                import traceback
                traceback.print_exc()
            
            context.update({
                'session_remaining_time': SessionManager.get_remaining_time(),
                'session_timeout_minutes': app.config.get('SESSION_TIMEOUT_MINUTES', 30),
            })
        return context
    
    # Importar rutas
    from routes import init_routes
    init_routes(app, db, Usuario, Producto, Venta, DetalleVenta, CajaDiaria, MovimientoCaja, Pago)
    
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5001)
