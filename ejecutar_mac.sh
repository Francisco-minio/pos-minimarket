#!/bin/bash

echo "========================================"
echo "   SISTEMA POS - PUNTO DE VENTA"
echo "   Ejecutando en macOS"
echo "========================================"
echo

echo "[1/4] Verificando Python3..."
python3 --version
if [ $? -ne 0 ]; then
    echo "ERROR: Python3 no está instalado"
    echo "Instala Python3 desde https://python.org"
    exit 1
fi
echo

echo "[2/4] Instalando dependencias..."
pip3 install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3 Werkzeug==2.3.7 fpdf2==2.7.6
if [ $? -ne 0 ]; then
    echo "ERROR: No se pudieron instalar las dependencias"
    exit 1
fi
echo

echo "[3/4] Verificando archivos..."
if [ ! -f "app.py" ]; then
    echo "ERROR: No se encontró app.py"
    exit 1
fi
if [ ! -f "models.py" ]; then
    echo "ERROR: No se encontró models.py"
    exit 1
fi
if [ ! -f "routes.py" ]; then
    echo "ERROR: No se encontró routes.py"
    exit 1
fi
echo

echo "[4/4] Iniciando servidor..."
echo
echo "========================================"
echo "  El sistema estará disponible en:"
echo "  http://localhost:8000"
echo
echo "  Credenciales de acceso:"
echo "  Usuario: admin"
echo "  Contraseña: admin123"
echo "========================================"
echo
echo "Presiona Ctrl+C para detener el servidor"
echo

python3 app.py
if [ $? -ne 0 ]; then
    echo
    echo "ERROR: La aplicación se detuvo inesperadamente"
    echo "Revisa los mensajes de error arriba"
    exit 1
fi
