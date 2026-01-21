# 🪟 **INSTALACIÓN DEL SISTEMA POS EN WINDOWS**

## 📋 **OPCIONES DE INSTALACIÓN**

### **Opción 1: Instalación Automática (Recomendada)**
```bash
# Ejecutar el instalador automático
install_pos.bat
```

### **Opción 2: Instalación Manual**
```bash
# 1. Instalar Python (si no está instalado)
# Descargar desde: https://www.python.org/downloads/
# IMPORTANTE: Marcar "Add Python to PATH"

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar el sistema
python pos_windows.py
```

### **Opción 3: Ejecutable Portable**
```bash
# 1. Construir ejecutable
build_windows.bat

# 2. El ejecutable estará en: dist\POS-Sistema\
# 3. Ejecutar: Iniciar_POS.bat
```

### **Opción 4: Instalador Completo con NSIS**
```bash
# 1. Instalar NSIS desde: https://nsis.sourceforge.io/Download
# 2. Construir instalador
build_installer.bat

# 3. El instalador estará listo: POS-Installer.exe
```

## 🚀 **INICIO RÁPIDO**

### **Después de la instalación:**
1. **Ejecutar el sistema** desde el escritorio o menú inicio
2. **Abrir navegador** en `http://localhost:5001`
3. **Iniciar sesión** con:
   - **admin** / **admin123** (Administrador)
   - **cajero** / **cajero123** (Cajero)
   - **inventario** / **inventario123** (Gestor de Inventario)

## 🔧 **REQUISITOS DEL SISTEMA**

### **Mínimos:**
- **Windows 7** o superior
- **Python 3.8** o superior
- **4 GB RAM**
- **500 MB** espacio en disco
- **Navegador web** (Chrome, Firefox, Edge)

### **Recomendados:**
- **Windows 10/11**
- **Python 3.9+**
- **8 GB RAM**
- **1 GB** espacio en disco
- **Conexión a internet** (para actualizaciones)

## 📁 **ESTRUCTURA DE ARCHIVOS**

```
POS-Sistema/
├── pos_windows.py          # Script principal para Windows
├── app.py                  # Aplicación Flask
├── models.py               # Modelos de base de datos
├── routes.py               # Rutas de la aplicación
├── config.py               # Configuración
├── permissions.py          # Control de acceso
├── requirements.txt        # Dependencias Python
├── templates/              # Plantillas HTML
├── static/                 # Archivos estáticos
├── pos.db                  # Base de datos SQLite
├── install_pos.bat         # Instalador automático
├── build_windows.bat       # Constructor de ejecutable
├── build_installer.bat     # Constructor de instalador
├── installer.nsi           # Script NSIS
└── pos.spec                # Configuración PyInstaller
```

## 🛠️ **CONFIGURACIÓN AVANZADA**

### **Cambiar Puerto:**
```python
# En pos_windows.py, línea 67
app.run(host='0.0.0.0', port=5001, debug=False)
# Cambiar 5001 por el puerto deseado
```

### **Configurar Base de Datos:**
```python
# En config.py
SQLALCHEMY_DATABASE_URI = "sqlite:///pos.db"
# Para PostgreSQL: "postgresql://usuario:password@localhost/pos"
```

### **Personalizar Usuarios:**
```python
# En pos_windows.py, líneas 25-40
# Modificar los usuarios por defecto
```

## 🔒 **SEGURIDAD**

### **Cambiar Contraseñas por Defecto:**
1. **Iniciar sesión** como admin
2. **Ir a Configuración** → **Usuarios**
3. **Cambiar contraseñas** de todos los usuarios
4. **Eliminar usuarios** no necesarios

### **Configurar Firewall:**
- **Puerto 5001** debe estar abierto para acceso local
- **No exponer** el puerto a internet sin autenticación

## 🐛 **SOLUCIÓN DE PROBLEMAS**

### **Error: "Python no encontrado"**
```bash
# Solución: Instalar Python y agregar al PATH
# 1. Descargar Python desde python.org
# 2. Durante instalación, marcar "Add Python to PATH"
# 3. Reiniciar terminal/CMD
```

### **Error: "Módulo no encontrado"**
```bash
# Solución: Instalar dependencias
pip install -r requirements.txt
```

### **Error: "Puerto en uso"**
```bash
# Solución: Cambiar puerto
# En pos_windows.py, cambiar port=5001 por port=5002
```

### **Error: "Base de datos bloqueada"**
```bash
# Solución: Cerrar otras instancias del sistema
# Verificar que no hay otra instancia ejecutándose
```

## 📞 **SOPORTE**

### **Logs del Sistema:**
- Los logs aparecen en la consola al ejecutar el sistema
- Para debug, cambiar `debug=False` a `debug=True` en pos_windows.py

### **Base de Datos:**
- Archivo: `pos.db` (SQLite)
- Backup: Copiar este archivo para respaldar datos
- Restaurar: Reemplazar con archivo de backup

### **Configuración:**
- Archivo: `config.py`
- Modificar según necesidades del negocio

## 🎯 **FUNCIONALIDADES INCLUIDAS**

### **✅ Gestión de Inventario:**
- Crear/editar productos
- Control de stock
- Productos a granel
- Alertas de stock bajo

### **✅ Punto de Venta:**
- Venta rápida con código de barras
- Múltiples métodos de pago
- Impresión de tickets
- Manejo de caja diaria

### **✅ Reportes:**
- Ventas del día
- Inventario actual
- Movimientos de caja
- Estadísticas generales

### **✅ Usuarios y Permisos:**
- Administrador (acceso total)
- Cajero (ventas y caja)
- Gestor de inventario (productos)

## 🚀 **PRÓXIMOS PASOS**

1. **Instalar el sistema** usando una de las opciones
2. **Configurar usuarios** y cambiar contraseñas
3. **Agregar productos** al inventario
4. **Abrir caja diaria** para comenzar ventas
5. **Capacitar usuarios** en el uso del sistema

**¡El sistema POS está listo para usar!** 🎉

