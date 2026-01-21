# INSTRUCCIONES PARA EJECUTAR EN MAC

## ✅ PROBLEMA SOLUCIONADO
- Error de sintaxis en utils.py corregido
- Base de datos corrupta eliminada
- Script específico para Mac creado

## 🚀 EJECUTAR LA APLICACIÓN EN MAC

### Opción 1: Terminal (Recomendado)
```bash
# 1. Abrir Terminal
# 2. Navegar al directorio del proyecto
cd /Users/franciscominio/Documents/Python/POS-CPANEL/POS-v2

# 3. Instalar dependencias
pip3 install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3 Werkzeug==2.3.7 fpdf2==2.7.6

# 4. Ejecutar la aplicación
python3 app.py
```

### Opción 2: Script Automático
```bash
# En Terminal, ejecutar:
./ejecutar_mac.sh
```

## 🌐 ACCESO AL SISTEMA
Una vez que veas el mensaje:
```
* Running on http://127.0.0.1:8000
* Debug mode: on
```

1. Abre Safari, Chrome o Firefox
2. Ve a: http://localhost:8000
3. Usa las credenciales:
   - Usuario: admin
   - Contraseña: admin123

## ✨ FUNCIONALIDADES DISPONIBLES
- ✅ Dashboard con resumen del sistema
- ✅ Gestión de Inventario completa
- ✅ Punto de Venta (Caja) funcional
- ✅ Búsqueda de productos por código de barras o nombre
- ✅ Control de stock automático
- ✅ Generación de SKU automático (12 dígitos correlativos)

## 🔧 SI HAY PROBLEMAS EN MAC
1. Verifica que Python3 esté instalado: `python3 --version`
2. Si no está instalado, instálalo desde https://python.org
3. Verifica que pip3 esté disponible: `pip3 --version`
4. Si hay errores de base de datos, elimina: `rm instance/pos.db`
5. Ejecuta nuevamente: `python3 app.py`

## 📱 USO EN MAC
- El sistema funciona perfectamente en Safari, Chrome y Firefox
- Es responsive y se adapta a diferentes tamaños de pantalla
- Puedes usar el sistema en MacBook, iMac o Mac Mini

¡EL SISTEMA ESTÁ COMPLETAMENTE FUNCIONAL EN MAC! 🎉
