# 🐧 Guía de Instalación en Linux - Sistema POS

## 📋 Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:

- **Python 3.8 o superior**
- **pip** (gestor de paquetes de Python)
- **git** (para clonar el repositorio)

### Verificar instalaciones:

```bash
python3 --version
pip3 --version
git --version
```

### Si no tienes Python instalado:

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv git -y
```

**Fedora/RHEL/CentOS:**
```bash
sudo dnf install python3 python3-pip git -y
```

**Arch Linux:**
```bash
sudo pacman -S python python-pip git
```

---

## 🚀 Instalación Paso a Paso

### 1. Clonar el Repositorio

```bash
# Navega a la carpeta donde quieres instalar el sistema
cd ~

# Clona el repositorio (reemplaza con tu URL de Git)
git clone <URL_DE_TU_REPOSITORIO> POS-v2
cd POS-v2
```

### 2. Crear Entorno Virtual

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate
```

**Nota:** Verás `(venv)` al inicio de tu terminal cuando el entorno esté activado.

### 3. Instalar Dependencias

```bash
# Actualizar pip
pip install --upgrade pip

# Instalar todas las dependencias del proyecto
pip install -r requirements.txt
```

### 4. Configurar la Base de Datos

El sistema creará automáticamente la base de datos SQLite en la primera ejecución, pero necesitas ejecutar el script de migración para los tipos de pago:

```bash
# Ejecutar migración de tipos de pago
python3 migrar_tipos_pago.py
```

### 5. Iniciar la Aplicación

```bash
# Iniciar el servidor
python3 app.py
```

La aplicación estará disponible en: `http://localhost:5001`

---

## 🔐 Usuarios por Defecto

Al iniciar el sistema por primera vez, se crearán los siguientes usuarios:

| Usuario | Contraseña | Rol |
|---------|------------|-----|
| admin | admin123 | Administrador |
| gestor | gestor123 | Gestor de Inventario |
| cajero | cajero123 | Cajero |

**⚠️ IMPORTANTE:** Cambia estas contraseñas después del primer inicio de sesión.

---

## 🔧 Configuración Adicional

### Ejecutar en Segundo Plano

Para mantener la aplicación corriendo después de cerrar la terminal:

```bash
# Usando nohup
nohup python3 app.py > pos.log 2>&1 &

# Ver el log en tiempo real
tail -f pos.log
```

### Detener la Aplicación

```bash
# Encontrar el proceso
ps aux | grep app.py

# Detener el proceso (reemplaza PID con el número del proceso)
kill PID
```

O más directo:

```bash
pkill -f "python3 app.py"
```

### Configurar como Servicio Systemd

Para que la aplicación se inicie automáticamente al arrancar el sistema:

1. Crear archivo de servicio:

```bash
sudo nano /etc/systemd/system/pos.service
```

2. Agregar el siguiente contenido (ajusta las rutas según tu instalación):

```ini
[Unit]
Description=Sistema POS Flask
After=network.target

[Service]
Type=simple
User=tu_usuario
WorkingDirectory=/home/tu_usuario/POS-v2
Environment="PATH=/home/tu_usuario/POS-v2/venv/bin"
ExecStart=/home/tu_usuario/POS-v2/venv/bin/python3 /home/tu_usuario/POS-v2/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

3. Habilitar y arrancar el servicio:

```bash
sudo systemctl daemon-reload
sudo systemctl enable pos.service
sudo systemctl start pos.service
```

4. Verificar el estado:

```bash
sudo systemctl status pos.service
```

5. Ver logs:

```bash
sudo journalctl -u pos.service -f
```

---

## 🌐 Acceso desde Otros Dispositivos en la Red

Para acceder al sistema desde otros dispositivos en tu red local:

1. Edita `app.py` y cambia:

```python
app.run(debug=False, host='0.0.0.0', port=5001)
```

2. Obtén tu IP local:

```bash
ip addr show | grep "inet " | grep -v 127.0.0.1
```

3. Accede desde otros dispositivos usando: `http://TU_IP:5001`

**⚠️ Firewall:** Asegúrate de que el puerto 5001 esté abierto:

```bash
# Ubuntu/Debian con UFW
sudo ufw allow 5001

# Fedora/RHEL con firewalld
sudo firewall-cmd --permanent --add-port=5001/tcp
sudo firewall-cmd --reload
```

---

## 🔄 Actualizar el Sistema

Para actualizar a la última versión:

```bash
# Navegar al directorio del proyecto
cd ~/POS-v2

# Activar entorno virtual
source venv/bin/activate

# Obtener últimos cambios
git pull

# Actualizar dependencias
pip install -r requirements.txt --upgrade

# Ejecutar migraciones si hay cambios en la BD
python3 migrar_tipos_pago.py

# Reiniciar la aplicación
pkill -f "python3 app.py"
python3 app.py
```

Si usas systemd:

```bash
cd ~/POS-v2
source venv/bin/activate
git pull
pip install -r requirements.txt --upgrade
python3 migrar_tipos_pago.py
sudo systemctl restart pos.service
```

---

## 🐛 Solución de Problemas

### Error: "Puerto 5001 en uso"

```bash
# Ver qué proceso está usando el puerto
sudo lsof -i :5001

# Detener el proceso
sudo kill -9 PID
```

### Error: "Permission denied" al instalar paquetes

```bash
# NO uses sudo con pip, en su lugar asegúrate de estar en el entorno virtual
source venv/bin/activate
pip install -r requirements.txt
```

### La base de datos no se crea

```bash
# Asegúrate de que el directorio instance exista
mkdir -p instance

# Verifica permisos
chmod -R 755 instance
```

### Problemas con pytz o timezone

```bash
# Reinstalar pytz
pip install --force-reinstall pytz==2025.2
```

---

## 📊 Mantenimiento

### Respaldo de la Base de Datos

```bash
# Crear respaldo
cp instance/pos.db instance/pos_backup_$(date +%Y%m%d_%H%M%S).db

# O crear un script de respaldo automático
#!/bin/bash
BACKUP_DIR="$HOME/pos_backups"
mkdir -p $BACKUP_DIR
cp instance/pos.db "$BACKUP_DIR/pos_backup_$(date +%Y%m%d_%H%M%S).db"

# Mantener solo los últimos 7 respaldos
ls -t $BACKUP_DIR/pos_backup_*.db | tail -n +8 | xargs -r rm
```

### Limpiar Logs

```bash
# Si usas nohup
echo "" > pos.log

# Si usas systemd
sudo journalctl --vacuum-time=7d
```

---

## 📱 Acceso Remoto Seguro (Opcional)

Para acceso remoto seguro a través de SSH:

```bash
# En el servidor Linux
ssh -L 5001:localhost:5001 usuario@ip_del_servidor

# Luego accede desde tu navegador a: http://localhost:5001
```

---

## ✅ Verificación de Instalación

Para verificar que todo está funcionando correctamente:

1. ✅ El servidor debe iniciar sin errores
2. ✅ Puedes acceder a `http://localhost:5001`
3. ✅ Puedes iniciar sesión con las credenciales por defecto
4. ✅ Puedes abrir caja como cajero
5. ✅ Puedes agregar productos como gestor
6. ✅ Puedes realizar una venta en el POS

---

## 📞 Soporte

Si encuentras algún problema durante la instalación:

1. Verifica los logs de la aplicación
2. Asegúrate de que todas las dependencias estén instaladas
3. Verifica que el entorno virtual esté activado
4. Revisa los permisos de archivos y directorios

---

## 🎉 ¡Listo!

Tu sistema POS ya está instalado y funcionando en Linux. 

**Próximos pasos recomendados:**
- Cambiar las contraseñas por defecto
- Configurar respaldos automáticos
- Configurar como servicio systemd para inicio automático
- Configurar acceso desde la red local si es necesario
