#!/bin/bash
echo "=== SISTEMA POS - PUNTO DE VENTA ==="
echo ""
echo "Instalando dependencias..."
pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Flask-Login==0.6.3 Werkzeug==2.3.7 fpdf2==2.7.6

echo ""
echo "Iniciando servidor..."
echo "El sistema estará disponible en: http://localhost:8000"
echo "Credenciales: admin / admin123"
echo ""
echo "Presiona Ctrl+C para detener el servidor"
echo ""

python app.py
