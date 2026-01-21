# 🪟 SISTEMA POS v2.0 - VERSIÓN WINDOWS COMPLETA

## 📦 **VERSIÓN INSTALABLE Y EJECUTABLE PARA WINDOWS**

Esta es la versión completa del Sistema POS v2.0 optimizada para Windows, con instalador profesional y ejecutable standalone.

---

## 🚀 **INICIO RÁPIDO**

### **Para Usuarios Finales:**

1. **Descargar el instalador:**
   - `POS-Sistema-v2-Installer.exe`

2. **Ejecutar e instalar:**
   - Doble clic en el instalador
   - Seguir el asistente
   - ¡Listo!

3. **Iniciar el sistema:**
   - Acceso directo en el escritorio
   - O desde el menú Inicio

4. **Iniciar sesión:**
   - Usuario: `admin`
   - Contraseña: `admin123`

**📖 Ver documentación completa:** `INSTALACION_WINDOWS_V2.md`

---

## 🔧 **PARA DESARROLLADORES**

### **Construir desde el Código Fuente:**

```bash
# 1. Instalar dependencias
pip install -r requirements.txt
pip install pyinstaller

# 2. Construir ejecutable e instalador
build_windows_v2.bat
```

### **Archivos Generados:**

- **Ejecutable:** `dist\POS-Sistema-v2\POS-Sistema-v2.exe`
- **Instalador:** `POS-Sistema-v2-Installer.exe` (si NSIS está instalado)

---

## 📁 **ARCHIVOS DE LA VERSIÓN v2.0**

### **Scripts Principales:**
- `pos_windows_v2.py` - Script principal mejorado para Windows
- `pos_v2.spec` - Configuración de PyInstaller
- `installer_v2.nsi` - Script de instalador NSIS
- `build_windows_v2.bat` - Script de construcción automatizado

### **Documentación:**
- `INSTALACION_WINDOWS_V2.md` - Guía completa de instalación
- `README_WINDOWS_V2.md` - Este archivo
- `REPORTE_MEJORAS_MINIMERCADO.md` - Análisis de mejoras
- `MEJORAS_CRITICAS.md` - Mejoras prioritarias

---

## ✨ **MEJORAS DE LA VERSIÓN v2.0**

### **Características:**
- ✅ Instalador profesional con NSIS
- ✅ Ejecutable standalone (no requiere Python instalado)
- ✅ Base de datos en directorio de datos de Windows
- ✅ Accesos directos en escritorio y menú inicio
- ✅ Desinstalador completo
- ✅ Detección automática de puerto disponible
- ✅ Apertura automática del navegador
- ✅ Verificación de dependencias
- ✅ Creación automática de usuarios por defecto
- ✅ Mensajes informativos mejorados
- ✅ Manejo de errores robusto

### **Mejoras Técnicas:**
- ✅ Configuración de rutas para Windows
- ✅ Uso de `%APPDATA%` para datos
- ✅ Verificación de versión de Python
- ✅ Instalación automática de dependencias faltantes
- ✅ Logs detallados en consola
- ✅ Banner informativo al inicio

---

## 📋 **REQUISITOS**

### **Para Ejecutar:**
- Windows 7 o superior (32 o 64 bits)
- 2 GB RAM mínimo
- 500 MB espacio en disco
- Permisos de administrador (solo para instalación)

### **Para Construir:**
- Python 3.8 o superior
- PyInstaller 6.3.0 o superior
- NSIS 3.0 o superior (opcional, para instalador)
- Dependencias de `requirements.txt`

---

## 🎯 **ESTRUCTURA DE INSTALACIÓN**

```
C:\Program Files\POS Solutions\Sistema POS v2.0\
├── POS-Sistema-v2.exe          # Ejecutable principal
├── Iniciar_POS.bat             # Script de inicio
├── README.txt                  # Documentación básica
├── uninstall.exe               # Desinstalador
└── Documentacion\              # Documentación completa

%APPDATA%\POS-Sistema\
├── pos.db                      # Base de datos SQLite
└── config.ini                  # Configuración
```

---

## 🔒 **SEGURIDAD**

### **Usuarios por Defecto:**
| Usuario | Contraseña | Rol |
|---------|------------|-----|
| `admin` | `admin123` | Administrador |
| `cajero` | `cajero123` | Cajero |
| `inventario` | `inventario123` | Gestor de Inventario |

**⚠️ IMPORTANTE:** Cambiar contraseñas después del primer inicio.

---

## 🛠️ **SOLUCIÓN DE PROBLEMAS**

### **Problemas Comunes:**

1. **"Puerto en uso":**
   - El sistema detecta automáticamente y usa otro puerto
   - Verificar en la consola qué puerto está usando

2. **"No se abre el navegador":**
   - Abrir manualmente: `http://localhost:5001`

3. **"Error de base de datos":**
   - Verificar permisos en `%APPDATA%\POS-Sistema\`
   - Ejecutar como administrador si es necesario

**📖 Ver más soluciones:** `INSTALACION_WINDOWS_V2.md`

---

## 📞 **SOPORTE**

- **Documentación completa:** `INSTALACION_WINDOWS_V2.md`
- **Reportes de mejoras:** `REPORTE_MEJORAS_MINIMERCADO.md`
- **Mejoras críticas:** `MEJORAS_CRITICAS.md`

---

## 📝 **NOTAS DE VERSIÓN**

### **v2.0 (Actual):**
- Versión completa para Windows
- Instalador profesional
- Ejecutable standalone
- Mejoras en manejo de errores
- Documentación completa

### **v1.0 (Anterior):**
- Versión básica
- Requería Python instalado
- Instalación manual

---

## ✅ **CHECKLIST DE CONSTRUCCIÓN**

Antes de distribuir, verificar:

- [ ] Ejecutable construido correctamente
- [ ] Instalador creado (si aplica)
- [ ] Documentación actualizada
- [ ] Usuarios por defecto funcionando
- [ ] Base de datos se crea correctamente
- [ ] Accesos directos funcionan
- [ ] Desinstalador funciona
- [ ] Sistema inicia sin errores
- [ ] Navegador se abre automáticamente
- [ ] Sistema funciona en red local

---

## 🎉 **¡LISTO PARA DISTRIBUIR!**

Una vez completada la construcción y verificación, el sistema está listo para distribuir.

**Archivos a distribuir:**
- `POS-Sistema-v2-Installer.exe` (recomendado)
- O carpeta `dist\POS-Sistema-v2\` (versión portátil)

---

**Versión:** 2.0  
**Fecha:** 2024  
**Estado:** ✅ Completo y Funcional

