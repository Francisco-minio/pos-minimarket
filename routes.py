from flask import render_template, request, redirect, url_for, session, flash, send_file, jsonify
from werkzeug.security import check_password_hash
from utils import generate_invoice_pdf
from permissions import login_required, role_required, admin_required, cajero_required, gestor_inventario_required, cajero_o_admin_required, gestor_o_admin_required, any_role_required
from datetime import datetime, date, timedelta
from session_manager import SessionManager
from timezone_utils import now_chile, get_today_chile, format_datetime_chile
import io
import csv

def init_routes(app, db, Usuario, Producto, Venta, DetalleVenta, CajaDiaria, MovimientoCaja, Pago):
    
    # Middleware para actualizar el rol en la sesión si cambió en la BD
    @app.before_request
    def update_session_role():
        if "user_id" in session:
            try:
                user = Usuario.query.get(session["user_id"])
                if user:
                    # Asegurar que el rol esté siempre actualizado en la sesión
                    session["user_role"] = user.rol
            except Exception as e:
                if app.debug:
                    print(f"ERROR actualizando rol en sesión: {e}")
    
    @app.route("/")
    def index():
        if "user_id" not in session:
            return redirect(url_for("login"))
        
        try:
            # Estadísticas para el dashboard
            total_productos = Producto.query.count()
            
            # Usar zona horaria de Chile con rango de fechas
            from timezone_utils import start_of_day_chile, end_of_day_chile
            hoy_chile = get_today_chile()
            inicio_dia = start_of_day_chile(hoy_chile)
            fin_dia = end_of_day_chile(hoy_chile)
            
            # Filtrar ventas del día usando rango de fechas
            total_ventas_hoy = Venta.query.filter(
                Venta.fecha_venta >= inicio_dia,
                Venta.fecha_venta <= fin_dia
            ).count()
            
            ventas_hoy = Venta.query.filter(
                Venta.fecha_venta >= inicio_dia,
                Venta.fecha_venta <= fin_dia
            ).all()
            total_ventas_hoy_monto = sum(venta.total for venta in ventas_hoy)
            
            productos_stock_bajo = Producto.query.filter(
                Producto.cantidad <= Producto.stock_minimo,
                Producto.sin_control_stock == False
            ).count()
            
            cajas_abiertas = CajaDiaria.query.filter_by(estado='abierta').count()
            
            ultimas_ventas = Venta.query.order_by(Venta.fecha_venta.desc()).limit(5).all()
            
            return render_template("index.html",
                total_productos=total_productos,
                total_ventas_hoy=total_ventas_hoy,
                total_ventas_hoy_monto=total_ventas_hoy_monto,
                productos_stock_bajo=productos_stock_bajo,
                cajas_abiertas=cajas_abiertas,
                ultimas_ventas=ultimas_ventas
            )
        except Exception as e:
            flash(f"Error al cargar dashboard: {str(e)}", "error")
            return render_template("index.html",
                total_productos=0,
                total_ventas_hoy=0,
                total_ventas_hoy_monto=0,
                productos_stock_bajo=0,
                cajas_abiertas=0,
                ultimas_ventas=[]
            )

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            usuario = request.form["usuario"]
            contrasena = request.form["contrasena"]
            
            user = Usuario.query.filter_by(usuario=usuario).first()
            if user and check_password_hash(user.contrasena, contrasena):
                session.clear()  # Limpiar sesión anterior
                session["user_id"] = user.id
                session["user_role"] = user.rol
                session.permanent = True
                # Configurar tiempo de sesión usando SessionManager
                SessionManager.set_session_timeout(30)  # 30 minutos
                # Debug: verificar que el rol se guardó
                if app.debug:
                    print(f"DEBUG LOGIN: Usuario {user.usuario} - Rol guardado: {session.get('user_role')} - Rol en BD: {user.rol}")
                flash("Inicio de sesión exitoso", "success")
                return redirect(url_for("index"))
            else:
                flash("Usuario o contraseña incorrectos", "error")
        
        return render_template("login.html")

    @app.route("/api/session-status")
    def session_status():
        """API para verificar estado de sesión"""
        if "user_id" not in session:
            return jsonify({"authenticated": False, "remaining_minutes": 0}), 401
        
        remaining_time = SessionManager.get_remaining_time()
        return jsonify({
            "authenticated": True,
            "remaining_minutes": remaining_time
        })
    
    @app.route("/api/extend-session", methods=["POST"])
    def extend_session():
        """API para extender sesión"""
        if "user_id" not in session:
            return jsonify({"error": "No autorizado"}), 401
        
        # Actualizar última actividad
        SessionManager.update_last_activity()
        
        return jsonify({
            "success": True,
            "remaining_minutes": SessionManager.get_remaining_time()
        })
    
    @app.route("/logout")
    def logout():
        session.clear()
        flash("Sesión cerrada correctamente", "info")
        return redirect(url_for("login"))

    @app.route("/caja")
    @cajero_o_admin_required  # Cajeros y administradores pueden acceder
    def caja_page():
        """Punto de venta mejorado y simplificado"""
        return render_template("caja_mejorada.html")
    
    @app.route("/caja_clasica")
    @cajero_o_admin_required
    def caja_clasica():
        """Punto de venta clásico (versión anterior)"""
        return render_template("caja.html")

    @app.route("/productos")
    @any_role_required  # Cualquier usuario autenticado puede ver productos
    def productos():
        # Obtener parámetro de búsqueda
        search_query = request.args.get("busqueda", "").strip()
        
        # Filtrar productos disponibles (con stock > 0) y buscar por nombre si hay query
        if search_query:
            productos = Producto.query.filter(
                Producto.cantidad > 0,
                Producto.nombre.ilike(f"%{search_query}%")
            ).all()
        else:
            productos = Producto.query.filter(Producto.cantidad > 0).all()
            
        return render_template("productos.html", productos=productos, busqueda=search_query)

    @app.route("/inventario")
    @gestor_o_admin_required  # Gestores de inventario y administradores pueden acceder
    def inventario():
        productos = Producto.query.all()
        return render_template("inventario.html", productos=productos)

    @app.route("/agregar_inventario", methods=["POST"])
    @gestor_o_admin_required
    def agregar_inventario():
        data = request.get_json()
        nombre = data.get("nombre", "").strip()
        precio = int(float(data.get("precio", 0)))  # Convertir a entero
        cantidad = int(data.get("cantidad", 0))
        codigo_barra = data.get("codigo_barra", "").strip()
        usar_sku = data.get("usar_sku", False)
        sin_control_stock = data.get("sin_control_stock", False)  # Productos a granel
        
        if not nombre or precio <= 0 or cantidad < 0:
            return jsonify({"error": "Datos inv��lidos"}), 400
        
        # Si no se proporciona c��digo de barras o se quiere usar SKU
        if not codigo_barra or usar_sku:
            # Generar SKU correlativo
            ultimo_producto = Producto.query.order_by(Producto.id.desc()).first()
            if ultimo_producto and ultimo_producto.codigo_barra.isdigit():
                try:
                    ultimo_sku = int(ultimo_producto.codigo_barra)
                    nuevo_sku = str(ultimo_sku + 1).zfill(12)  # 12 d��gitos
                except ValueError:
                    nuevo_sku = "100000000001"  # SKU inicial
            else:
                nuevo_sku = "100000000001"  # SKU inicial
            
            codigo_barra = nuevo_sku
        
        # Verificar si el c��digo de barras ya existe
        producto_existente = Producto.query.filter_by(codigo_barra=codigo_barra).first()
        if producto_existente:
            return jsonify({"error": "Ya existe un producto con ese c��digo de barras"}), 400
        
        # Crear nuevo producto
        nuevo_producto = Producto(
            codigo_barra=codigo_barra,
            nombre=nombre,
            precio=precio,
            cantidad=cantidad,
            sin_control_stock=sin_control_stock
        )
        
        try:
            db.session.add(nuevo_producto)
            db.session.commit()
            return jsonify({
                "success": True,
                "producto": {
                    "id": nuevo_producto.id,
                    "codigo_barra": nuevo_producto.codigo_barra,
                    "nombre": nuevo_producto.nombre,
                    "precio": nuevo_producto.precio,
                    "cantidad": nuevo_producto.cantidad,
                    "sin_control_stock": nuevo_producto.sin_control_stock
                }
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Error al crear el producto"}), 500

    @app.route("/ajustar_stock/<int:producto_id>", methods=["POST"])
    @gestor_o_admin_required
    def ajustar_stock(producto_id):
        data = request.get_json()
        cantidad = int(data.get("cantidad", 0))
        operacion = data.get("operacion", "agregar")  # "agregar" o "quitar"
        
        producto = Producto.query.get(producto_id)
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404
        
        if operacion == "agregar":
            producto.cantidad += cantidad
        elif operacion == "quitar":
            if producto.cantidad < cantidad:
                return jsonify({"error": "No hay suficiente stock"}), 400
            producto.cantidad -= cantidad
        
        try:
            db.session.commit()
            return jsonify({
                "success": True,
                "nueva_cantidad": producto.cantidad
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Error al actualizar el inventario"}), 500

    @app.route("/editar_inventario/<int:producto_id>", methods=["POST"])
    @gestor_o_admin_required
    def editar_inventario(producto_id):
        try:
            data = request.get_json()
            if not data:
                return jsonify({"error": "No se recibieron datos"}), 400

            nombre = data.get("nombre", "").strip()
            precio = int(float(data.get("precio", 0)))  # Convertir a entero
            codigo_barra = data.get("codigo_barra", "").strip()
            sin_control_stock = data.get("sin_control_stock", False)
            
            if not nombre or precio <= 0:
                return jsonify({"error": "Datos inv��lidos"}), 400
            
            producto = Producto.query.get(producto_id)
            if not producto:
                return jsonify({"error": "Producto no encontrado"}), 404
            
            # Verificar si el nuevo c��digo de barras ya existe (si es diferente al actual)
            if codigo_barra != producto.codigo_barra:
                producto_existente = Producto.query.filter_by(codigo_barra=codigo_barra).first()
                if producto_existente:
                    return jsonify({"error": "Ya existe un producto con ese c��digo de barras"}), 400
            
            # Actualizar datos
            producto.nombre = nombre
            producto.precio = precio
            producto.codigo_barra = codigo_barra
            producto.sin_control_stock = sin_control_stock
            
            db.session.commit()
            
            return jsonify({
                "success": True,
                "producto": {
                    "id": producto.id,
                    "codigo_barra": producto.codigo_barra,
                    "nombre": producto.nombre,
                    "precio": producto.precio,
                    "cantidad": producto.cantidad,
                    "sin_control_stock": producto.sin_control_stock
                }
            })
        except ValueError:
            db.session.rollback()
            return jsonify({"error": "Datos inv��lidos"}), 400
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Error al actualizar el producto"}), 500

    @app.route("/eliminar_inventario/<int:producto_id>", methods=["DELETE"])
    @gestor_o_admin_required
    def eliminar_inventario(producto_id):
        producto = Producto.query.get(producto_id)
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404
        
        try:
            db.session.delete(producto)
            db.session.commit()
            return jsonify({"success": True})
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Error al eliminar el producto"}), 500

    @app.route("/subir_csv_productos", methods=["POST"])
    @gestor_o_admin_required
    def subir_csv_productos():
        """Ruta para subir productos desde un archivo CSV"""
        if 'archivo_csv' not in request.files:
            return jsonify({"error": "No se proporcionó ningún archivo"}), 400
        
        archivo = request.files['archivo_csv']
        
        if archivo.filename == '':
            return jsonify({"error": "No se seleccionó ningún archivo"}), 400
        
        if not archivo.filename.endswith('.csv'):
            return jsonify({"error": "El archivo debe ser un CSV"}), 400
        
        try:
            # Leer el archivo CSV
            stream = io.StringIO(archivo.stream.read().decode("UTF8"), newline=None)
            csv_reader = csv.DictReader(stream)
            
            productos_creados = []
            productos_actualizados = []
            errores = []
            fila_num = 1
            
            # Obtener el último SKU para generar códigos automáticos
            ultimo_producto = Producto.query.order_by(Producto.id.desc()).first()
            if ultimo_producto and ultimo_producto.codigo_barra.isdigit():
                try:
                    ultimo_sku = int(ultimo_producto.codigo_barra)
                    siguiente_sku = ultimo_sku + 1
                except ValueError:
                    siguiente_sku = 100000000001
            else:
                siguiente_sku = 100000000001
            
            # Procesar cada fila del CSV
            for fila in csv_reader:
                fila_num += 1
                
                try:
                    # Obtener datos de la fila (case-insensitive para los nombres de columnas)
                    nombre = fila.get('nombre', '').strip() or fila.get('Nombre', '').strip() or fila.get('NOMBRE', '').strip()
                    precio_str = fila.get('precio', '').strip() or fila.get('Precio', '').strip() or fila.get('PRECIO', '').strip()
                    codigo_barra = fila.get('codigo_barra', '').strip() or fila.get('Codigo_Barra', '').strip() or fila.get('codigo', '').strip() or fila.get('Codigo', '').strip() or fila.get('CODIGO_BARRA', '').strip()
                    cantidad_str = fila.get('cantidad', '0').strip() or fila.get('Cantidad', '0').strip() or fila.get('CANTIDAD', '0').strip()
                    stock_minimo_str = fila.get('stock_minimo', '0').strip() or fila.get('Stock_Minimo', '0').strip() or fila.get('STOCK_MINIMO', '0').strip()
                    sin_control_stock_str = fila.get('sin_control_stock', 'False').strip() or fila.get('Sin_Control_Stock', 'False').strip() or fila.get('SIN_CONTROL_STOCK', 'False').strip()
                    
                    # Validar campos obligatorios
                    if not nombre:
                        errores.append(f"Fila {fila_num}: Nombre es obligatorio")
                        continue
                    
                    if not precio_str:
                        errores.append(f"Fila {fila_num}: Precio es obligatorio")
                        continue
                    
                    # Convertir precio a entero
                    try:
                        precio = int(float(precio_str))
                        if precio <= 0:
                            errores.append(f"Fila {fila_num}: El precio debe ser mayor a 0")
                            continue
                    except ValueError:
                        errores.append(f"Fila {fila_num}: Precio inválido: {precio_str}")
                        continue
                    
                    # Convertir cantidad
                    try:
                        cantidad = int(float(cantidad_str)) if cantidad_str else 0
                        if cantidad < 0:
                            cantidad = 0
                    except ValueError:
                        cantidad = 0
                    
                    # Convertir stock_minimo
                    try:
                        stock_minimo = int(float(stock_minimo_str)) if stock_minimo_str else 0
                        if stock_minimo < 0:
                            stock_minimo = 0
                    except ValueError:
                        stock_minimo = 0
                    
                    # Convertir sin_control_stock
                    sin_control_stock = sin_control_stock_str.lower() in ('true', '1', 'si', 'sí', 'yes', 'verdadero')
                    
                    # Generar código de barras si no se proporciona
                    if not codigo_barra:
                        # Asegurar que el SKU generado no exista
                        while True:
                            codigo_barra = str(siguiente_sku).zfill(12)
                            producto_existente_sku = Producto.query.filter_by(codigo_barra=codigo_barra).first()
                            if not producto_existente_sku:
                                break
                            siguiente_sku += 1
                        siguiente_sku += 1
                    
                    # Verificar si el producto ya existe
                    producto_existente = Producto.query.filter_by(codigo_barra=codigo_barra).first()
                    
                    if producto_existente:
                        # Actualizar producto existente
                        producto_existente.nombre = nombre
                        producto_existente.precio = precio
                        producto_existente.cantidad = cantidad
                        producto_existente.stock_minimo = stock_minimo
                        producto_existente.sin_control_stock = sin_control_stock
                        productos_actualizados.append({
                            "codigo_barra": codigo_barra,
                            "nombre": nombre
                        })
                    else:
                        # Crear nuevo producto
                        nuevo_producto = Producto(
                            codigo_barra=codigo_barra,
                            nombre=nombre,
                            precio=precio,
                            cantidad=cantidad,
                            stock_minimo=stock_minimo,
                            sin_control_stock=sin_control_stock
                        )
                        db.session.add(nuevo_producto)
                        productos_creados.append({
                            "codigo_barra": codigo_barra,
                            "nombre": nombre
                        })
                    
                except Exception as e:
                    errores.append(f"Fila {fila_num}: Error al procesar - {str(e)}")
                    continue
            
            # Confirmar todos los cambios
            db.session.commit()
            
            # Preparar respuesta
            respuesta = {
                "success": True,
                "productos_creados": len(productos_creados),
                "productos_actualizados": len(productos_actualizados),
                "total_procesados": len(productos_creados) + len(productos_actualizados),
                "errores": len(errores),
                "detalles_creados": productos_creados[:10],  # Primeros 10 para no saturar
                "detalles_actualizados": productos_actualizados[:10],
                "mensajes_errores": errores[:20]  # Primeros 20 errores
            }
            
            return jsonify(respuesta)
            
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": f"Error al procesar el archivo CSV: {str(e)}"}), 500

    @app.route("/get_last_sku")
    @gestor_o_admin_required
    def get_last_sku():
        last_product = Producto.query.order_by(Producto.id.desc()).first()
        if last_product and last_product.codigo_barra.isdigit() and len(last_product.codigo_barra) == 12:
            next_sku = int(last_product.codigo_barra) + 1
        else:
            next_sku = 100000000001 # Starting SKU
        return jsonify({"last_sku": str(next_sku)})

    @app.route("/buscar_producto")
    def buscar_producto():
        codigo_barra = request.args.get("codigo_barra", "").strip()
        if not codigo_barra:
            return jsonify({"error": "C��digo de barras requerido"}), 400

        producto = Producto.query.filter_by(codigo_barra=codigo_barra).first()
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404

        return jsonify({
            "codigo_barra": producto.codigo_barra,
            "nombre": producto.nombre,
            "precio": producto.precio,
            "cantidad": producto.cantidad,
            "sin_control_stock": producto.sin_control_stock
        })

    @app.route("/buscar_producto_por_nombre")
    def buscar_producto_por_nombre():
        if "user_id" not in session:
            return jsonify({"error": "No autorizado"}), 401
        
        nombre = request.args.get("nombre", "").strip()
        if not nombre:
            return jsonify({"error": "Nombre requerido"}), 400
        
        # Buscar productos que contengan el nombre (case insensitive)
        productos = Producto.query.filter(
            Producto.nombre.ilike(f"%{nombre}%")
        ).limit(10).all()
        
        if not productos:
            return jsonify({"error": "No se encontraron productos"})
        
        return jsonify({
            "productos": [
                {
                    "codigo_barra": p.codigo_barra,
                    "nombre": p.nombre,
                    "precio": p.precio,
                    "cantidad": p.cantidad,
                    "sin_control_stock": p.sin_control_stock
                } for p in productos
            ]
        })

    @app.route("/agregar_producto", methods=["POST"])
    def agregar_producto():
        if "user_id" not in session:
            return jsonify({"error": "No autorizado"}), 401
        
        data = request.get_json()
        codigo_barra = data.get("codigo_barra", "").strip()
        nombre = data.get("nombre", "").strip()
        precio = float(data.get("precio", 0))
        cantidad = int(data.get("cantidad", 1))
        
        if not codigo_barra or not nombre or precio <= 0:
            return jsonify({"error": "Datos inv��lidos"}), 400
        
        # Verificar si el producto ya existe
        producto_existente = Producto.query.filter_by(codigo_barra=codigo_barra).first()
        if producto_existente:
            return jsonify({"error": "Ya existe un producto con ese c��digo de barras"}), 400
        
        # Crear nuevo producto
        nuevo_producto = Producto(
            codigo_barra=codigo_barra,
            nombre=nombre,
            precio=precio,
            cantidad=cantidad
        )
        
        try:
            db.session.add(nuevo_producto)
            db.session.commit()
            return jsonify({
                "success": True,
                "producto": {
                    "id": nuevo_producto.id,
                    "codigo_barra": nuevo_producto.codigo_barra,
                    "nombre": nuevo_producto.nombre,
                    "precio": nuevo_producto.precio,
                    "cantidad": nuevo_producto.cantidad
                }
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Error al agregar el producto"}), 500

    @app.route("/finalizar_venta", methods=["POST"])
    def finalizar_venta():
        if "user_id" not in session:
            return jsonify({"error": "No autorizado"}), 401
        
        data = request.get_json()
        productos = data.get("productos", [])
        total = int(float(data.get("total", 0)))  # Convertir a entero
        tipo_pago = data.get("tipo_pago", "efectivo")  # efectivo o tarjeta
        pagos = data.get("pagos", [])  # lista de {medio, monto, referencia}
        
        if not productos or total <= 0:
            return jsonify({"error": "Datos inválidos"}), 400
        
        # Validar caja abierta (buscar cualquier caja abierta, no solo del día)
        cajero_actual = Usuario.query.get(session["user_id"])
        
        # Buscar caja abierta del cajero o cualquier caja si es admin
        if cajero_actual.rol == "admin":
            caja_actual = CajaDiaria.query.filter_by(estado="abierta").order_by(CajaDiaria.fecha_apertura.asc()).first()
        else:
            caja_actual = CajaDiaria.query.filter_by(id_cajero_apertura=session["user_id"], estado="abierta").first()
        
        if not caja_actual:
            return jsonify({"error": "No hay caja abierta. Debes abrir caja antes de vender."}), 400
        
        # Validar pagos (si se envían): suma debe coincidir con total
        if pagos:
            try:
                suma_pagos = sum(int(float(p.get("monto", 0))) for p in pagos)  # Convertir a enteros
            except Exception:
                return jsonify({"error": "Formato de pagos inválido"}), 400
            if abs(suma_pagos - total) > 0.01:
                return jsonify({"error": "La suma de los pagos no coincide con el total"}), 400
        
        try:
            # Obtener el cajero actual
            cajero = Usuario.query.get(session["user_id"])
            if not cajero:
                return jsonify({"error": "Cajero no encontrado"}), 404
            
            # Crear venta
            venta = Venta(
                total=total,
                id_cajero=cajero.id,
                tipo_pago=tipo_pago
            )
            db.session.add(venta)
            
            # Crear detalles de venta e impactar stock si corresponde
            for item in productos:
                codigo_barra = (item.get("codigo_barra") or "").strip()
                nombre_item = (item.get("nombre") or "").strip()
                sin_control_stock = item.get("sin_control_stock", False)
                
                # Determinar si es producto del inventario o ítem manual
                prod = None
                if codigo_barra:
                    prod = Producto.query.filter_by(codigo_barra=codigo_barra).first()
                    # Si el producto existe en BD, usar su flag sin_control_stock
                    if prod:
                        sin_control_stock = prod.sin_control_stock
                
                # Para productos a granel (sin control de stock), usar el valor ingresado manualmente
                if sin_control_stock:
                    # Producto a granel: usar subtotal o valor_venta como precio_unitario
                    subtotal = int(float(item.get("subtotal", 0) or item.get("valor_venta", 0) or item.get("precio", 0)))
                    cantidad = 1  # Siempre 1 para productos a granel
                    precio_unitario = subtotal  # El precio unitario es el valor ingresado manualmente
                    
                    if precio_unitario <= 0 or not nombre_item:
                        db.session.rollback()
                        return jsonify({"error": f"Valor de venta inválido para {nombre_item}"}), 400
                else:
                    # Producto normal: usar precio y cantidad estándar
                    cantidad = int(item.get("cantidad", 0))
                    precio_unitario = int(float(item.get("precio", 0)))  # Convertir a entero
                    
                    if cantidad <= 0 or precio_unitario <= 0 or not nombre_item:
                        db.session.rollback()
                        return jsonify({"error": "Ítem de venta inválido"}), 400
                
                # Crear detalle (usa 'MANUAL' si no hay código)
                detalle = DetalleVenta(
                    id_venta=venta.id,
                    codigo_barra=codigo_barra if codigo_barra else "MANUAL",
                    cantidad=cantidad,
                    precio_unitario=precio_unitario,
                    descripcion=nombre_item if nombre_item else (prod.nombre if prod else "Item")
                )
                db.session.add(detalle)
                
                # Reducir stock sólo si el producto existe en inventario Y tiene control de stock
                if prod and not prod.sin_control_stock:
                    if prod.cantidad < cantidad:
                        db.session.rollback()
                        return jsonify({"error": f"Stock insuficiente para {prod.nombre}"}), 400
                    prod.cantidad -= cantidad
            
            # Registrar pagos (si vienen informados)
            for p in pagos:
                nuevo_pago = Pago(
                    venta_id=venta.id,
                    medio=(p.get("medio") or "").lower(),
                    monto=int(float(p.get("monto", 0))),  # Convertir a entero
                    referencia=p.get("referencia")
                )
                db.session.add(nuevo_pago)
            
            # Commit de la transacción de venta
            db.session.commit()

            # Registrar venta en caja diaria (una sola vez)
            registrar_venta_en_caja(venta.id, total, tipo_pago)
            
            return jsonify({
                "success": True,
                "venta_id": venta.id
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": "Error al finalizar la venta"}), 500

    @app.route("/reportes")
    @admin_required
    def reportes():
        """Página de reportes con estadísticas del sistema"""
        try:
            # Estadísticas generales
            total_productos = Producto.query.count()
            total_ventas = Venta.query.count()
            # Usar zona horaria de Chile con rango de fechas
            from timezone_utils import start_of_day_chile, end_of_day_chile
            hoy_chile = get_today_chile()
            inicio_dia = start_of_day_chile(hoy_chile)
            fin_dia = end_of_day_chile(hoy_chile)
            
            total_ventas_hoy = Venta.query.filter(
                Venta.fecha_venta >= inicio_dia,
                Venta.fecha_venta <= fin_dia
            ).count()
            
            # Ventas del día
            ventas_hoy = Venta.query.filter(
                Venta.fecha_venta >= inicio_dia,
                Venta.fecha_venta <= fin_dia
            ).all()
            
            total_ventas_hoy_monto = sum(venta.total for venta in ventas_hoy)
            
            # Productos con stock bajo
            productos_stock_bajo = Producto.query.filter(
                Producto.cantidad <= Producto.stock_minimo,
                Producto.sin_control_stock == False
            ).all()
            
            # Cajas abiertas
            cajas_abiertas = CajaDiaria.query.filter_by(estado="abierta").count()
            
            # Últimas ventas
            ultimas_ventas = Venta.query.order_by(Venta.fecha_venta.desc()).limit(10).all()
            
            # Ventas por día (últimos 7 días)
            fecha_inicio = hoy_chile - timedelta(days=6)
            ventas_por_dia = db.session.query(
                db.func.date(Venta.fecha_venta).label("fecha"),
                db.func.count(Venta.id).label("cantidad"),
                db.func.sum(Venta.total).label("total")
            ).filter(
                db.func.date(Venta.fecha_venta) >= fecha_inicio
            ).group_by(db.func.date(Venta.fecha_venta)).all()
            
            return render_template("reportes.html",
                total_productos=total_productos,
                total_ventas=total_ventas,
                total_ventas_hoy=total_ventas_hoy,
                total_ventas_hoy_monto=total_ventas_hoy_monto,
                productos_stock_bajo=productos_stock_bajo,
                cajas_abiertas=cajas_abiertas,
                ultimas_ventas=ultimas_ventas,
                ventas_por_dia=ventas_por_dia
            )
        except Exception as e:
            flash(f"Error al generar reportes: {str(e)}", "error")
            return render_template("reportes.html",
                total_productos=0,
                total_ventas=0,
                total_ventas_hoy=0,
                total_ventas_hoy_monto=0,
                productos_stock_bajo=[],
                cajas_abiertas=0,
                ultimas_ventas=[],
                ventas_por_dia=[]
            )

    @app.route("/configuracion")
    def configuracion():
        if "user_id" not in session:
            flash("Por favor inicia sesi��n para acceder a esta p��gina", "error")
            return redirect(url_for("login"))
        return render_template("configuracion.html")

    # ========================= RUTAS DE CAJA DIARIA =========================
    
    @app.route("/estado_cajas")
    @cajero_o_admin_required
    def estado_cajas():
        """Ver estado de todas las cajas: abiertas y por cerrar"""
        from datetime import datetime, timedelta
        
        # Obtener todas las cajas abiertas
        cajas_abiertas = CajaDiaria.query.filter_by(estado="abierta").order_by(CajaDiaria.fecha_apertura.desc()).all()
        
        # Calcular información adicional para cada caja
        cajas_info = []
        ahora = now_chile()
        limite_24hrs = ahora - timedelta(hours=24)
        
        for caja in cajas_abiertas:
            tiempo_transcurrido = ahora - caja.fecha_apertura
            horas = int(tiempo_transcurrido.total_seconds() / 3600)
            minutos = int((tiempo_transcurrido.total_seconds() % 3600) / 60)
            
            # Determinar si requiere atención (más de 24 horas)
            requiere_atencion = caja.fecha_apertura < limite_24hrs
            
            # Calcular días transcurridos
            dias = tiempo_transcurrido.days
            
            cajas_info.append({
                'caja': caja,
                'horas': horas,
                'minutos': minutos,
                'dias': dias,
                'requiere_atencion': requiere_atencion,
                'total_ventas': caja.total_ventas or 0,
                'monto_esperado': caja.calcular_monto_esperado()
            })
        
        # Obtener últimas cajas cerradas (últimos 7 días)
        fecha_limite = get_today_chile() - timedelta(days=7)
        cajas_recientes = CajaDiaria.query.filter(
            CajaDiaria.estado == "cerrada",
            CajaDiaria.fecha >= fecha_limite
        ).order_by(CajaDiaria.fecha_cierre.desc()).limit(20).all()
        
        return render_template("estado_cajas.html",
                             cajas_info=cajas_info,
                             cajas_recientes=cajas_recientes,
                             total_abiertas=len(cajas_abiertas))
    
    @app.route("/gestion_caja")
    @cajero_o_admin_required
    def gestion_caja():
        """Página principal de gestión de caja"""
        hoy = get_today_chile()
        
        # Buscar caja abierta para hoy
        caja_actual = CajaDiaria.query.filter_by(fecha=hoy, estado="abierta").first()
        
        # Si no hay caja abierta, buscar la última caja del día (puede estar cerrada)
        if not caja_actual:
            caja_actual = CajaDiaria.query.filter_by(fecha=hoy).order_by(CajaDiaria.id.desc()).first()
        
        # Obtener historial de cajas (últimos 30 días)
        historial = CajaDiaria.query.order_by(CajaDiaria.fecha.desc()).limit(30).all()
        
        return render_template("gestion_caja.html", 
                             caja_actual=caja_actual, 
                             historial=historial,
                             hoy=hoy)
    
    @app.route("/abrir_caja", methods=["GET", "POST"])
    @cajero_o_admin_required
    def abrir_caja():
        """Abrir caja del día con validaciones de seguridad estrictas"""
        if request.method == "POST":
            hoy = get_today_chile()
            usuario_actual = Usuario.query.get(session["user_id"])
            
            # VALIDACIÓN 1: Verificar si ya existe una caja abierta hoy
            caja_existente = CajaDiaria.query.filter_by(fecha=hoy, estado="abierta").first()
            if caja_existente:
                # Verificar si el mismo cajero intenta abrir otra caja
                if caja_existente.id_cajero_apertura == session["user_id"]:
                    flash("Ya tienes una caja abierta. Debes cerrarla antes de abrir otra.", "error")
                else:
                    flash(f"Ya existe una caja abierta por {caja_existente.cajero_apertura.usuario}. Solo puede haber una caja abierta a la vez.", "error")
                return redirect(url_for("gestion_caja"))
            
            # VALIDACIÓN 2: Obtener y validar monto inicial
            try:
                monto_inicial = int(float(request.form.get("monto_inicial", 0)))
            except (ValueError, TypeError):
                flash("El monto inicial debe ser un número válido", "error")
                return redirect(url_for("abrir_caja"))
            
            # VALIDACIÓN 3: Validar monto inicial razonable (como supermercado)
            MONTO_MINIMO = 0  # Puede ser 0 para apertura sin efectivo
            MONTO_MAXIMO = 1000000  # Límite máximo de seguridad (1 millón)
            
            if monto_inicial < MONTO_MINIMO:
                flash(f"El monto inicial no puede ser menor a ${MONTO_MINIMO:,}", "error")
                return redirect(url_for("abrir_caja"))
            
            if monto_inicial > MONTO_MAXIMO:
                flash(f"El monto inicial excede el límite máximo de ${MONTO_MAXIMO:,}. Contacte al administrador.", "error")
                return redirect(url_for("abrir_caja"))
            
            # VALIDACIÓN 4: Verificar que el usuario tenga permisos
            if usuario_actual.rol not in ["admin", "cajero"]:
                flash("No tienes permisos para abrir caja", "error")
                return redirect(url_for("gestion_caja"))
            
            observaciones = request.form.get("observaciones_apertura", "").strip()
            
            # Crear nueva caja diaria
            nueva_caja = CajaDiaria(
                fecha=hoy,
                monto_inicial=monto_inicial,
                id_cajero_apertura=session["user_id"],
                observaciones_apertura=observaciones,
                estado="abierta",
                monto_esperado=monto_inicial  # Inicialmente igual al monto inicial
            )
            
            db.session.add(nueva_caja)
            db.session.commit()
            
            # Registrar movimiento inicial si hay monto
            if monto_inicial > 0:
                movimiento = MovimientoCaja(
                    id_caja_diaria=nueva_caja.id,
                    tipo="ingreso",
                    monto=monto_inicial,
                    descripcion=f"Apertura de caja - Monto inicial (Cajero: {usuario_actual.usuario})",
                    id_usuario=session["user_id"]
                )
                db.session.add(movimiento)
                db.session.commit()
            
            # Registrar evento de auditoría
            try:
                from models import AuditoriaEvento
                evento = AuditoriaEvento(
                    usuario_id=session["user_id"],
                    accion="ABRIR_CAJA",
                    entidad="CajaDiaria",
                    entidad_id=nueva_caja.id,
                    payload={
                        "monto_inicial": monto_inicial,
                        "fecha": str(hoy),
                        "cajero": usuario_actual.usuario
                    }
                )
                db.session.add(evento)
                db.session.commit()
            except Exception:
                pass  # Si no existe el modelo de auditoría, continuar
            
            flash(f"✅ Caja abierta exitosamente con monto inicial de ${monto_inicial:,} por {usuario_actual.usuario}", "success")
            return redirect(url_for("gestion_caja"))
        
        return render_template("abrir_caja.html")
    
    @app.route("/cerrar_caja", methods=["GET", "POST"])
    @app.route("/cerrar_caja/<int:caja_id>", methods=["GET", "POST"])
    @cajero_o_admin_required
    def cerrar_caja(caja_id=None):
        """Cerrar caja del día con validaciones de seguridad estrictas (como supermercado)"""
        hoy = get_today_chile()
        usuario_actual = Usuario.query.get(session["user_id"])
        
        # Si se especifica un ID de caja, buscar esa caja específica
        if caja_id:
            caja_actual = CajaDiaria.query.filter_by(id=caja_id, estado="abierta").first()
        else:
            # Buscar caja abierta del cajero actual o cualquier caja abierta si es admin
            if usuario_actual.rol == "admin":
                caja_actual = CajaDiaria.query.filter_by(estado="abierta").order_by(CajaDiaria.fecha_apertura.asc()).first()
            else:
                caja_actual = CajaDiaria.query.filter_by(id_cajero_apertura=session["user_id"], estado="abierta").first()
        
        # VALIDACIÓN 1: Verificar que exista una caja abierta
        if not caja_actual:
            todas_cajas_abiertas = CajaDiaria.query.filter_by(estado="abierta").all()
            if todas_cajas_abiertas:
                flash(f"Hay {len(todas_cajas_abiertas)} caja(s) abiertas, pero no tienes permiso para cerrar ninguna", "error")
            else:
                flash("No hay ninguna caja abierta para cerrar", "error")
            return redirect(url_for("gestion_caja"))
        
        # VALIDACIÓN 2: Verificar que el cajero que cierra sea el mismo que abrió (o admin)
        if caja_actual.id_cajero_apertura != session["user_id"] and usuario_actual.rol != "admin":
            cajero_apertura = Usuario.query.get(caja_actual.id_cajero_apertura)
            flash(f"⚠️ SEGURIDAD: Esta caja fue abierta por {cajero_apertura.usuario}. Solo el mismo cajero o un administrador puede cerrarla.", "error")
            return redirect(url_for("gestion_caja"))
        
        if request.method == "POST":
            # VALIDACIÓN 3: Obtener y validar monto final
            try:
                monto_final = int(float(request.form.get("monto_final", 0)))
            except (ValueError, TypeError):
                flash("El monto final debe ser un número válido", "error")
                return redirect(url_for("cerrar_caja"))
            
            if monto_final < 0:
                flash("El monto final no puede ser negativo", "error")
                return redirect(url_for("cerrar_caja"))
            
            observaciones = request.form.get("observaciones_cierre", "").strip()
            
            # Calcular valores
            monto_esperado = caja_actual.calcular_monto_esperado()
            diferencia = monto_final - monto_esperado
            tiempo_turno = caja_actual.calcular_tiempo_turno()
            
            # VALIDACIÓN 4: Verificar tiempo mínimo de turno (opcional, pero recomendado)
            TIEMPO_MINIMO_MINUTOS = 5  # Mínimo 5 minutos de turno
            if tiempo_turno < TIEMPO_MINIMO_MINUTOS:
                flash(f"⚠️ ADVERTENCIA: El turno duró solo {tiempo_turno} minutos. ¿Está seguro de cerrar?", "warning")
            
            # VALIDACIÓN 5: Verificar diferencia máxima permitida
            DIFERENCIA_MAXIMA_PERMITIDA = 5000  # $5,000 máximo de diferencia
            requiere_autorizacion = abs(diferencia) > DIFERENCIA_MAXIMA_PERMITIDA
            
            # Si requiere autorización y no es admin, solicitar autorización
            if requiere_autorizacion and usuario_actual.rol != "admin":
                # Verificar si ya fue autorizado
                autorizacion_codigo = request.form.get("codigo_autorizacion", "")
                if not autorizacion_codigo:
                    flash(f"⚠️ AUTORIZACIÓN REQUERIDA: La diferencia de ${abs(diferencia):,} excede el límite permitido de ${DIFERENCIA_MAXIMA_PERMITIDA:,}. Se requiere autorización de supervisor.", "error")
                    return render_template("cerrar_caja.html", 
                                         caja=caja_actual, 
                                         monto_esperado=monto_esperado,
                                         diferencia=diferencia,
                                         requiere_autorizacion=True,
                                         tiempo_turno=tiempo_turno)
                
                # Validar código de autorización (buscar usuario admin)
                admin_autorizador = Usuario.query.filter_by(rol="admin").first()
                if not admin_autorizador or not admin_autorizador.check_password(autorizacion_codigo):
                    flash("❌ Código de autorización inválido", "error")
                    return render_template("cerrar_caja.html", 
                                         caja=caja_actual, 
                                         monto_esperado=monto_esperado,
                                         diferencia=diferencia,
                                         requiere_autorizacion=True,
                                         tiempo_turno=tiempo_turno)
                
                # Registrar autorización
                caja_actual.requiere_autorizacion = True
                caja_actual.autorizado_por = admin_autorizador.id
                caja_actual.fecha_autorizacion = now_chile()
                caja_actual.motivo_autorizacion = f"Diferencia de ${abs(diferencia):,} - Autorizado por {admin_autorizador.usuario}"
            
            # Actualizar caja
            caja_actual.monto_final = monto_final
            caja_actual.fecha_cierre = now_chile()
            caja_actual.id_cajero_cierre = session["user_id"]
            caja_actual.observaciones_cierre = observaciones
            caja_actual.estado = "cerrada"
            caja_actual.diferencia_cierre = diferencia
            caja_actual.monto_esperado = monto_esperado
            caja_actual.tiempo_turno_minutos = tiempo_turno
            
            # Si hay diferencia, registrar ajuste
            if abs(diferencia) > 0:  # Cualquier diferencia se registra
                tipo_ajuste = "ingreso" if diferencia > 0 else "egreso"
                descripcion_ajuste = f"Ajuste de cierre - {'Sobrante' if diferencia > 0 else 'Faltante'}: ${abs(diferencia):,}"
                
                movimiento_ajuste = MovimientoCaja(
                    id_caja_diaria=caja_actual.id,
                    tipo="ajuste",
                    monto=abs(diferencia),
                    descripcion=descripcion_ajuste,
                    id_usuario=session["user_id"]
                )
                db.session.add(movimiento_ajuste)
            
            db.session.commit()
            
            # Registrar evento de auditoría
            try:
                from models import AuditoriaEvento
                evento = AuditoriaEvento(
                    usuario_id=session["user_id"],
                    accion="CERRAR_CAJA",
                    entidad="CajaDiaria",
                    entidad_id=caja_actual.id,
                    payload={
                        "monto_inicial": caja_actual.monto_inicial,
                        "monto_final": monto_final,
                        "monto_esperado": monto_esperado,
                        "diferencia": diferencia,
                        "tiempo_turno_minutos": tiempo_turno,
                        "total_ventas": caja_actual.total_ventas,
                        "total_transacciones": caja_actual.total_transacciones,
                        "requiere_autorizacion": requiere_autorizacion,
                        "cajero_cierre": usuario_actual.usuario
                    }
                )
                db.session.add(evento)
                db.session.commit()
            except Exception:
                pass  # Si no existe el modelo de auditoría, continuar
            
            # Mensaje de éxito con información detallada
            mensaje = f"✅ Caja cerrada exitosamente por {usuario_actual.usuario}"
            if diferencia != 0:
                mensaje += f". Diferencia: ${diferencia:+,}"
            if requiere_autorizacion:
                mensaje += " (Requiere autorización)"
            
            flash(mensaje, "success" if abs(diferencia) <= 100 else "warning")
            return redirect(url_for("gestion_caja"))
        
        # Calcular totales para mostrar en el template
        monto_esperado = caja_actual.calcular_monto_esperado()
        tiempo_turno = caja_actual.calcular_tiempo_turno()
        
        return render_template("cerrar_caja.html", 
                             caja=caja_actual, 
                             monto_esperado=monto_esperado,
                             tiempo_turno=tiempo_turno,
                             requiere_autorizacion=False)
    
    @app.route("/movimientos_caja/<int:caja_id>")
    @cajero_o_admin_required
    def movimientos_caja(caja_id):
        """Ver movimientos de una caja específica"""
        caja = CajaDiaria.query.get_or_404(caja_id)
        movimientos = MovimientoCaja.query.filter_by(id_caja_diaria=caja_id).order_by(MovimientoCaja.fecha_movimiento.desc()).all()
        
        return render_template("movimientos_caja.html", 
                             caja=caja, 
                             movimientos=movimientos)
    
    # Función auxiliar para registrar ventas en la caja
    def registrar_venta_en_caja(venta_id, total_venta, tipo_pago="efectivo"):
        """Registrar una venta en la caja diaria actual"""
        # Buscar cualquier caja abierta del cajero actual
        cajero_actual = Usuario.query.get(session["user_id"])
        
        # Buscar caja abierta del cajero o cualquier caja si es admin
        if cajero_actual and cajero_actual.rol == "admin":
            caja_actual = CajaDiaria.query.filter_by(estado="abierta").order_by(CajaDiaria.fecha_apertura.asc()).first()
        else:
            caja_actual = CajaDiaria.query.filter_by(id_cajero_apertura=session["user_id"], estado="abierta").first()
        
        if caja_actual:
            # Actualizar totales de la caja
            caja_actual.total_ventas += total_venta
            caja_actual.total_transacciones += 1
            
            # Actualizar totales por tipo de pago
            if tipo_pago == "efectivo":
                caja_actual.total_efectivo = (caja_actual.total_efectivo or 0) + total_venta
            elif tipo_pago == "tarjeta":
                caja_actual.total_tarjeta = (caja_actual.total_tarjeta or 0) + total_venta
            
            # Crear movimiento de venta
            movimiento = MovimientoCaja(
                id_caja_diaria=caja_actual.id,
                tipo="venta",
                monto=total_venta,
                descripcion=f"Venta #{venta_id} ({tipo_pago})",
                id_usuario=session["user_id"],
                id_venta=venta_id
            )
            
            db.session.add(movimiento)
            db.session.commit()
            
            return True
        return False
