# INSTRUCCIONES PARA EJECUTAR EL SISTEMA POS

## 1. Instalar Dependencias
Abre una terminal y ejecuta:
```bash
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3 Werkzeug==2.3.7 fpdf2==2.7.6
```

## 2. Ejecutar la Aplicación
En la terminal, navega al directorio del proyecto y ejecuta:
```bash
python app.py
```

## 3. Abrir en el Navegador
Una vez que veas el mensaje "Running on http://127.0.0.1:8000", abre tu navegador y ve a:
```
http://localhost:8000
```

## 4. Credenciales de Acceso
- Usuario: admin
- Contraseña: admin123

## 5. Si hay errores
Si ves errores relacionados con la base de datos, elimina el archivo:
```
instance/pos.db
```
Y vuelve a ejecutar la aplicación.

## Funcionalidades Disponibles:
- Dashboard con resumen del sistema
- Gestión de Inventario (agregar, editar, eliminar productos)
- Punto de Venta (caja) con búsqueda por código de barras o nombre
- Control de stock automático
- Generación de SKU automático (12 dígitos correlativos)

¡El sistema está completamente funcional y listo para usar!
