# Nuevas rutas para manejo de caja diaria

# ========================= RUTAS DE CAJA DIARIA =========================

@app.route("/gestion_caja")
@cajero_o_admin_required
def gestion_caja():
    \"\"\"Página principal de gestión de caja\"\"\"
    hoy = date.today()
    caja_actual = CajaDiaria.query.filter_by(fecha=hoy).first()
    
    # Obtener historial de cajas (últimos 30 días)
    historial = CajaDiaria.query.order_by(CajaDiaria.fecha.desc()).limit(30).all()
    
    return render_template("gestion_caja.html", 
                         caja_actual=caja_actual, 
                         historial=historial,
                         hoy=hoy)

@app.route("/abrir_caja", methods=["GET", "POST"])
@cajero_o_admin_required
def abrir_caja():
    \"\"\"Abrir caja del d��a\"\"\"
    if request.method == "POST":
        hoy = date.today()
        
        # Verificar si ya existe una caja abierta hoy
        caja_existente = CajaDiaria.query.filter_by(fecha=hoy).first()
        if caja_existente:
            flash("Ya existe una caja abierta para el d��a de hoy", "error")
            return redirect(url_for("gestion_caja"))
        
        # Crear nueva caja diaria
        monto_inicial = float(request.form.get("monto_inicial", 0))
        observaciones = request.form.get("observaciones_apertura", "")
        
        nueva_caja = CajaDiaria(
            fecha=hoy,
            monto_inicial=monto_inicial,
            id_cajero_apertura=session["user_id"],
            observaciones_apertura=observaciones,
            estado="abierta"
        )
        
        db.session.add(nueva_caja)
        db.session.commit()
        
        # Registrar movimiento inicial si hay monto
        if monto_inicial > 0:
            movimiento = MovimientoCaja(
                id_caja_diaria=nueva_caja.id,
                tipo="ingreso",
                monto=monto_inicial,
                descripcion=f"Apertura de caja - Monto inicial",
                id_usuario=session["user_id"]
            )
            db.session.add(movimiento)
            db.session.commit()
        
        flash(f"Caja abierta exitosamente con monto inicial de \", "success")
        return redirect(url_for("gestion_caja"))
    
    return render_template("abrir_caja.html")

@app.route("/cerrar_caja", methods=["GET", "POST"])
@cajero_o_admin_required
def cerrar_caja():
    \"\"\"Cerrar caja del d��a\"\"\"
    hoy = date.today()
    caja_actual = CajaDiaria.query.filter_by(fecha=hoy, estado="abierta").first()
    
    if not caja_actual:
        flash("No hay una caja abierta para cerrar hoy", "error")
        return redirect(url_for("gestion_caja"))
    
    if request.method == "POST":
        monto_final = float(request.form.get("monto_final", 0))
        observaciones = request.form.get("observaciones_cierre", "")
        
        # Actualizar caja
        caja_actual.monto_final = monto_final
        caja_actual.fecha_cierre = datetime.utcnow()
        caja_actual.id_cajero_cierre = session["user_id"]
        caja_actual.observaciones_cierre = observaciones
        caja_actual.estado = "cerrada"
        
        # Calcular diferencia
        monto_esperado = caja_actual.monto_inicial + caja_actual.total_ventas
        diferencia = monto_final - monto_esperado
        
        # Si hay diferencia, registrar ajuste
        if abs(diferencia) > 0.01:  # Considerar diferencias mayores a 1 centavo
            tipo_ajuste = "ingreso" if diferencia > 0 else "egreso"
            descripcion_ajuste = f"Ajuste de cierre - {'Sobrante' if diferencia > 0 else 'Faltante'}: \"
            
            movimiento_ajuste = MovimientoCaja(
                id_caja_diaria=caja_actual.id,
                tipo=tipo_ajuste,
                monto=abs(diferencia),
                descripcion=descripcion_ajuste,
                id_usuario=session["user_id"]
            )
            db.session.add(movimiento_ajuste)
        
        db.session.commit()
        
        flash(f"Caja cerrada exitosamente. Diferencia: \", "success")
        return redirect(url_for("gestion_caja"))
    
    # Calcular totales para mostrar en el template
    monto_esperado = caja_actual.monto_inicial + caja_actual.total_ventas
    
    return render_template("cerrar_caja.html", 
                         caja=caja_actual, 
                         monto_esperado=monto_esperado)

@app.route("/movimientos_caja/<int:caja_id>")
@cajero_o_admin_required
def movimientos_caja(caja_id):
    \"\"\"Ver movimientos de una caja espec��fica\"\"\"
    caja = CajaDiaria.query.get_or_404(caja_id)
    movimientos = MovimientoCaja.query.filter_by(id_caja_diaria=caja_id).order_by(MovimientoCaja.fecha_movimiento.desc()).all()
    
    return render_template("movimientos_caja.html", 
                         caja=caja, 
                         movimientos=movimientos)

@app.route("/agregar_movimiento", methods=["POST"])
@cajero_o_admin_required
def agregar_movimiento():
    \"\"\"Agregar movimiento manual a la caja (ingreso/egreso)\"\"\"
    hoy = date.today()
    caja_actual = CajaDiaria.query.filter_by(fecha=hoy, estado="abierta").first()
    
    if not caja_actual:
        return jsonify({"success": False, "error": "No hay caja abierta"})
    
    try:
        data = request.get_json()
        tipo = data.get("tipo")  # ingreso o egreso
        monto = float(data.get("monto", 0))
        descripcion = data.get("descripcion", "")
        
        if not tipo or not monto or not descripcion:
            return jsonify({"success": False, "error": "Datos incompletos"})
        
        if tipo not in ["ingreso", "egreso"]:
            return jsonify({"success": False, "error": "Tipo de movimiento inv��lido"})
        
        # Crear movimiento
        movimiento = MovimientoCaja(
            id_caja_diaria=caja_actual.id,
            tipo=tipo,
            monto=monto,
            descripcion=descripcion,
            id_usuario=session["user_id"]
        )
        
        db.session.add(movimiento)
        db.session.commit()
        
        return jsonify({"success": True, "message": f"Movimiento de {tipo} registrado correctamente"})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# Funci��n auxiliar para registrar ventas en la caja
def registrar_venta_en_caja(venta_id, total_venta):
    \"\"\"Registrar una venta en la caja diaria actual\"\"\"
    hoy = date.today()
    caja_actual = CajaDiaria.query.filter_by(fecha=hoy, estado="abierta").first()
    
    if caja_actual:
        # Actualizar totales de la caja
        caja_actual.total_ventas += total_venta
        caja_actual.total_transacciones += 1
        
        # Crear movimiento de venta
        movimiento = MovimientoCaja(
            id_caja_diaria=caja_actual.id,
            tipo="venta",
            monto=total_venta,
            descripcion=f"Venta #{venta_id}",
            id_usuario=session["user_id"],
            id_venta=venta_id
        )
        
        db.session.add(movimiento)
        db.session.commit()
        
        return True
    return False
