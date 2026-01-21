# 🪟 INSTALACIÓN DE SISTEMA POS v2.0 PARA WINDOWS

## 📋 **VERSIÓN COMPLETA E INSTALABLE**

Esta guía explica cómo instalar y usar el Sistema POS v2.0 en Windows como una aplicación nativa instalable y ejecutable.

---

## 🎯 **OPCIONES DE INSTALACIÓN**

### **OPCIÓN 1: Instalador Automático (Recomendado)** ⭐

#### **Requisitos:**
- Windows 7 o superior (32 o 64 bits)
- Permisos de administrador
- Conexión a Internet (solo para primera instalación)

#### **Pasos:**
1. **Descargar el instalador:**
   - Archivo: `POS-Sistema-v2-Installer.exe`
   - Tamaño aproximado: 150 MB

2. **Ejecutar el instalador:**
   - Hacer doble clic en `POS-Sistema-v2-Installer.exe`
   - Si aparece advertencia de Windows Defender, hacer clic en "Más información" → "Ejecutar de todas formas"
   - Aceptar permisos de administrador si se solicitan

3. **Seguir el asistente:**
   - Leer y aceptar la licencia
   - Seleccionar componentes (recomendado: todos)
   - Elegir directorio de instalación (por defecto: `C:\Program Files\POS Solutions\Sistema POS v2.0`)
   - Hacer clic en "Instalar"

4. **Finalizar instalación:**
   - El instalador creará accesos directos en:
     - Escritorio
     - Menú Inicio → POS Solutions → Sistema POS v2.0
   - Opcionalmente, iniciar el sistema automáticamente

5. **Iniciar el sistema:**
   - Hacer doble clic en el acceso directo del escritorio
   - O desde el menú Inicio: `POS Solutions → Sistema POS v2.0 → Sistema POS v2.0`
   - El sistema se abrirá automáticamente en el navegador

---

### **OPCIÓN 2: Ejecutable Portátil** 📦

#### **Requisitos:**
- Windows 7 o superior
- No requiere instalación

#### **Pasos:**
1. **Extraer archivos:**
   - Descomprimir el archivo `POS-Sistema-v2-Portable.zip`
   - Extraer en cualquier carpeta (ej: `C:\POS-Sistema`)

2. **Ejecutar:**
   - Hacer doble clic en `Iniciar_POS.bat`
   - El sistema se iniciará automáticamente

3. **Usar:**
   - El sistema funciona igual que la versión instalada
   - Los datos se guardan en: `%APPDATA%\POS-Sistema\`

---

## 🔧 **CONSTRUCCIÓN DESDE EL CÓDIGO FUENTE**

Si deseas construir el instalador desde el código fuente:

### **Requisitos:**
- Python 3.8 o superior
- PyInstaller 6.3.0 o superior
- NSIS 3.0 o superior (opcional, para crear instalador)
- Git (opcional)

### **Pasos:**

1. **Clonar o descargar el repositorio:**
   ```bash
   git clone <url-del-repositorio>
   cd POS-v2
   ```

2. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   ```

3. **Construir ejecutable:**
   ```bash
   build_windows_v2.bat
   ```

4. **Crear instalador (opcional):**
   - Instalar NSIS desde: https://nsis.sourceforge.io/
   - Ejecutar:
     ```bash
     makensis installer_v2.nsi
     ```

5. **Resultado:**
   - Ejecutable: `dist\POS-Sistema-v2\POS-Sistema-v2.exe`
   - Instalador: `POS-Sistema-v2-Installer.exe` (si se usó NSIS)

---

## 🚀 **PRIMER INICIO**

### **1. Iniciar el Sistema:**
- Hacer doble clic en el acceso directo o ejecutar `Iniciar_POS.bat`
- Esperar a que se abra la consola (puede tardar 10-30 segundos)
- El navegador se abrirá automáticamente en: `http://localhost:5001`

### **2. Iniciar Sesión:**
Usar uno de los siguientes usuarios por defecto:

| Usuario | Contraseña | Rol |
|---------|------------|-----|
| `admin` | `admin123` | Administrador |
| `cajero` | `cajero123` | Cajero |
| `inventario` | `inventario123` | Gestor de Inventario |

### **3. Cambiar Contraseñas (IMPORTANTE):**
1. Iniciar sesión como `admin`
2. Ir a Configuración → Usuarios
3. Cambiar las contraseñas por defecto
4. Crear nuevos usuarios según necesidad

---

## 📁 **ESTRUCTURA DE ARCHIVOS**

### **Archivos de Instalación:**
```
C:\Program Files\POS Solutions\Sistema POS v2.0\
├── POS-Sistema-v2.exe          # Ejecutable principal
├── Iniciar_POS.bat             # Script de inicio
├── README.txt                  # Documentación básica
├── uninstall.exe               # Desinstalador
└── Documentacion\              # Documentación completa (opcional)
    ├── INSTALACION_WINDOWS.md
    ├── README.md
    └── ...
```

### **Archivos de Datos:**
```
%APPDATA%\POS-Sistema\
├── pos.db                      # Base de datos SQLite
└── config.ini                  # Configuración del sistema
```

---

## ⚙️ **CONFIGURACIÓN**

### **Puerto del Servidor:**
- Por defecto: `5001`
- Si el puerto está ocupado, el sistema usará automáticamente otro puerto (5002-5009)
- Para cambiar manualmente, editar `config.py` antes de construir

### **Base de Datos:**
- Ubicación: `%APPDATA%\POS-Sistema\pos.db`
- Tipo: SQLite (no requiere servidor de base de datos)
- Backup: Copiar el archivo `pos.db` periódicamente

### **Acceso desde Red Local:**
- El sistema está configurado para aceptar conexiones desde otros dispositivos
- URL desde otros dispositivos: `http://[IP-DEL-SERVIDOR]:5001`
- Ejemplo: `http://192.168.1.100:5001`

---

## 🔒 **SEGURIDAD**

### **Recomendaciones:**
1. ✅ Cambiar contraseñas por defecto inmediatamente
2. ✅ Usar contraseñas seguras
3. ✅ No compartir credenciales
4. ✅ Hacer backups regulares de `pos.db`
5. ✅ Mantener el sistema actualizado
6. ✅ Usar firewall para restringir acceso si es necesario

### **Backup de Datos:**
1. Cerrar el sistema POS
2. Copiar el archivo: `%APPDATA%\POS-Sistema\pos.db`
3. Guardar en ubicación segura (USB, nube, etc.)
4. Hacer backups diarios o semanales según necesidad

---

## 🛠️ **SOLUCIÓN DE PROBLEMAS**

### **Problema: "Python no encontrado"**
**Solución:**
- El ejecutable incluye Python, no requiere instalación
- Si aparece este error, reinstalar el sistema

### **Problema: "Puerto 5001 en uso"**
**Solución:**
- El sistema detecta automáticamente y usa otro puerto
- Verificar en la consola qué puerto está usando
- O cerrar la aplicación que está usando el puerto 5001

### **Problema: "No se abre el navegador"**
**Solución:**
- Abrir manualmente el navegador
- Ir a: `http://localhost:5001`
- Verificar que el servidor esté corriendo (ver consola)

### **Problema: "Error al iniciar base de datos"**
**Solución:**
1. Cerrar el sistema
2. Verificar permisos en: `%APPDATA%\POS-Sistema\`
3. Ejecutar como administrador si es necesario
4. Si persiste, eliminar `pos.db` (se recreará automáticamente)

### **Problema: "El sistema se cierra inesperadamente"**
**Solución:**
1. Verificar logs en la consola
2. Verificar espacio en disco
3. Verificar permisos de escritura
4. Reinstalar el sistema

### **Problema: "No puedo acceder desde otro dispositivo"**
**Solución:**
1. Verificar que el firewall permita conexiones en el puerto 5001
2. Verificar que ambos dispositivos estén en la misma red
3. Usar la IP correcta del servidor
4. Verificar que el servidor esté corriendo

---

## 📞 **SOPORTE**

### **Información del Sistema:**
- **Versión:** 2.0
- **Plataforma:** Windows 7/8/10/11
- **Arquitectura:** 32 y 64 bits
- **Requisitos:** 2 GB RAM, 500 MB espacio en disco

### **Recursos:**
- Documentación: Ver carpeta `Documentacion\`
- Reportes de mejoras: `REPORTE_MEJORAS_MINIMERCADO.md`
- Mejoras críticas: `MEJORAS_CRITICAS.md`

---

## 🔄 **ACTUALIZACIONES**

### **Actualizar el Sistema:**
1. Hacer backup de `pos.db`
2. Desinstalar versión anterior (opcional, pero recomendado)
3. Instalar nueva versión
4. Restaurar `pos.db` si es necesario

### **Verificar Versión:**
- Ver en: Menú Inicio → POS Solutions → Sistema POS v2.0 → Propiedades
- O en: Panel de Control → Programas → Sistema POS v2.0

---

## ❌ **DESINSTALACIÓN**

### **Método 1: Desde el Menú Inicio**
1. Menú Inicio → POS Solutions → Sistema POS v2.0 → Desinstalar
2. Seguir el asistente de desinstalación
3. Elegir si eliminar o conservar los datos

### **Método 2: Desde Panel de Control**
1. Panel de Control → Programas → Desinstalar un programa
2. Seleccionar "Sistema POS v2.0"
3. Hacer clic en "Desinstalar"
4. Seguir el asistente

### **Método 3: Ejecutar Desinstalador**
1. Ir a: `C:\Program Files\POS Solutions\Sistema POS v2.0\`
2. Ejecutar: `uninstall.exe`
3. Seguir el asistente

### **Nota sobre Datos:**
- Por defecto, los datos (`pos.db`) se conservan
- Si deseas eliminar todo, seleccionar "Eliminar datos" durante la desinstalación
- **ADVERTENCIA:** Eliminar datos borrará todas las ventas, productos e inventario

---

## ✅ **VERIFICACIÓN DE INSTALACIÓN**

### **Checklist:**
- [ ] Sistema instalado correctamente
- [ ] Accesos directos creados
- [ ] Sistema inicia sin errores
- [ ] Navegador se abre automáticamente
- [ ] Puedo iniciar sesión con usuarios por defecto
- [ ] Base de datos creada en `%APPDATA%\POS-Sistema\`
- [ ] Sistema funciona correctamente

---

## 🎉 **¡LISTO PARA USAR!**

Una vez completada la instalación y verificación, el sistema está listo para usar.

**Próximos pasos:**
1. Cambiar contraseñas por defecto
2. Configurar productos e inventario
3. Abrir caja diaria
4. Comenzar a realizar ventas

**¡Bienvenido al Sistema POS v2.0!** 🛒

---

**Fecha de actualización:** 2024
**Versión del documento:** 2.0

