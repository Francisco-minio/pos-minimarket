# 🛒 Sistema POS (Point of Sale) - Punto de Venta

Sistema completo de Punto de Venta (POS) desarrollado en Python con Flask, diseñado para minimercados y pequeños negocios. Incluye gestión de inventario, ventas, caja, reportes y control de usuarios con roles.

## ✨ Características Principales

### 👥 Sistema de Usuarios
- **Roles múltiples**: Administrador, Cajero, Supervisor
- **Control de permisos** por rol
- **Gestión de sesiones** con auto-logout
- **Autenticación segura** con contraseñas encriptadas

### 📦 Gestión de Inventario
- Agregar, editar y eliminar productos
- Búsqueda rápida por código de barras o nombre
- Soporte para **productos a granel** (vendidos por peso/unidad)
- Control de stock en tiempo real
- **Pistola lectora de código de barras** compatible

### 💰 Sistema de Caja
- Apertura y cierre de caja diaria
- Registro de ventas con múltiples métodos de pago:
  - Efectivo
  - Tarjeta de débito
  - Tarjeta de crédito
  - Transferencia
  - Pago mixto (combinación de métodos)
- Cálculo automático de vueltos
- Movimientos de caja (ingresos/egresos)
- Arqueo de caja al cierre

### 📊 Reportes
- Reporte de ventas por período
- Reporte de inventario
- Historial de cajas
- Exportación a PDF
- Gráficos y estadísticas

### 💵 Formato CLP (Pesos Chilenos)
- Todos los valores en formato chileno ($)
- Sin decimales (valores enteros)
- Separador de miles con punto

## 🚀 Instalación

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git

### Instalación en Linux

```bash
# 1. Clonar el repositorio
git clone https://github.com/Francisco-minio/pos-minimarket.git
cd pos-minimarket

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python3 app.py
```

La aplicación estará disponible en: `http://localhost:5001`

### Instalación en macOS

```bash
# 1. Clonar el repositorio
git clone https://github.com/Francisco-minio/pos-minimarket.git
cd pos-minimarket

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python3 app.py
```

### Instalación en Windows

```powershell
# 1. Clonar el repositorio
git clone https://github.com/Francisco-minio/pos-minimarket.git
cd pos-minimarket

# 2. Crear entorno virtual
python -m venv venv
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python app.py
```

## 🔐 Credenciales por Defecto

Al iniciar la aplicación por primera vez, se crea automáticamente un usuario administrador:

```
Usuario: admin
Contraseña: admin123
```

**⚠️ IMPORTANTE:** Cambia estas credenciales inmediatamente después del primer inicio.

## 📁 Estructura del Proyecto

```
POS-v2/
├── app.py                 # Aplicación principal
├── models.py             # Modelos de base de datos
├── routes.py             # Rutas y endpoints
├── config.py             # Configuración
├── session_manager.py    # Gestión de sesiones
├── permissions.py        # Control de permisos
├── utils.py              # Utilidades
├── timezone_utils.py     # Manejo de zona horaria
├── requirements.txt      # Dependencias
├── templates/           # Plantillas HTML
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── caja.html
│   ├── inventario.html
│   ├── ventas.html
│   └── ...
├── static/              # Archivos estáticos
│   ├── css/
│   ├── js/
│   └── vendor/
└── instance/            # Base de datos (generada automáticamente)
    └── pos.db
```

## 🛠️ Tecnologías Utilizadas

- **Backend**: Flask (Python)
- **Base de Datos**: SQLite con SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **Plantillas**: SB Admin 2
- **Autenticación**: Flask-Login
- **Zona Horaria**: America/Santiago (Chile)

## 📋 Funcionalidades Detalladas

### Módulo de Ventas
1. Búsqueda rápida de productos (por código o nombre)
2. Soporte para pistola lectora de código de barras
3. Productos a granel (venta por peso/cantidad variable)
4. Múltiples métodos de pago
5. Cálculo automático de totales y vueltos
6. Impresión de ticket (opcional)

### Módulo de Inventario
1. CRUD completo de productos
2. Control de stock
3. Búsqueda y filtrado
4. Categorización de productos
5. Productos con y sin código de barras

### Módulo de Caja
1. Apertura de caja con monto inicial
2. Registro de ventas
3. Movimientos de efectivo (ingresos/egresos)
4. Cierre de caja con arqueo
5. Historial de cajas

### Módulo de Usuarios
1. Creación y edición de usuarios
2. Asignación de roles
3. Control de permisos por rol:
   - **Admin**: Acceso total
   - **Supervisor**: Gestión de inventario y reportes
   - **Cajero**: Solo ventas y caja

### Módulo de Reportes
1. Reporte de ventas por período
2. Reporte de productos más vendidos
3. Reporte de inventario
4. Historial de cajas
5. Exportación a PDF

## 🔧 Configuración

### Zona Horaria
El sistema está configurado para usar la zona horaria de Chile (America/Santiago). Para cambiarla, edita el archivo `config.py`:

```python
TIMEZONE = 'America/Santiago'  # Cambiar según necesidad
```

### Puerto de Ejecución
Por defecto, la aplicación se ejecuta en el puerto `5001`. Para cambiarlo, edita `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Cambiar puerto aquí
```

### Tiempo de Sesión
El tiempo de inactividad antes del auto-logout es de 30 minutos. Para cambiarlo, edita `config.py`:

```python
SESSION_TIMEOUT_MINUTES = 30  # Cambiar según necesidad
```

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError"
Asegúrate de que el entorno virtual está activado y las dependencias instaladas:

```bash
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### Error: "Address already in use"
El puerto 5001 está ocupado. Cierra el proceso o cambia el puerto:

```bash
# Linux/Mac
lsof -ti:5001 | xargs kill -9

# Windows (PowerShell como Admin)
netstat -ano | findstr :5001
taskkill /PID <PID> /F
```

### Base de datos corrupta
Elimina la base de datos y se recreará automáticamente:

```bash
rm -rf instance/pos.db
python3 app.py
```

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👨‍💻 Autor

Francisco Minio

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Si encuentras algún problema o tienes preguntas, por favor abre un issue en GitHub.

---

⭐ Si este proyecto te fue útil, no olvides darle una estrella en GitHub
