from datetime import date
from io import StringIO
import csv

from flask import Flask, render_template, request, redirect, url_for, flash, Response

from src.estado import caso_abc, mp_lotes, kardex_mp, ordenes, orden_id_counter, ultimo_informe
from src.calculos.inventario import ingresar_lote, requisicion_materiales
from src.calculos.ordenes import calcular_costo_orden
from src.modelos.orden_trabajo import OrdenDeTrabajo
from src.validacion import (
    validar_texto, validar_entero, validar_entero_positivo,
    validar_decimal, validar_decimal_positivo,
    validar_porcentaje, armar_mensaje_error,
)

app = Flask(__name__)
app.secret_key = "costeo-abc-dev-key"


def f_soles(valor: float) -> str:
    return f"S/. {valor:,.2f}"

app.jinja_env.filters["soles"] = f_soles


@app.route("/")
def index():
    saldo_mp = sum(l.cantidad * l.costo_unitario for l in mp_lotes)
    ordenes_abiertas = sum(1 for o in ordenes if o.estado == "abierta")
    ultima_orden = ordenes[-1] if ordenes else None
    return render_template("index.html",
                         saldo_mp=saldo_mp,
                         ordenes_abiertas=ordenes_abiertas,
                         ultima_orden=ultima_orden,
                         num_productos_abc=len(caso_abc.productos),
                         caso_abc=caso_abc)


# =====================================================================
# INVENTARIO
# =====================================================================
@app.route("/inventario", methods=["GET", "POST"])
def inventario_dashboard():
    resultado = None
    error = None

    if request.method == "POST":
        accion = request.form.get("accion", "")

        if accion == "ingresar":
            errores = []
            ok_cant, cantidad, e1 = validar_entero_positivo(request.form.get("cantidad", ""), "Cantidad")
            errores.extend(e1)
            ok_costo, costo_unitario, e2 = validar_decimal(request.form.get("costo_unitario", ""), "Costo unitario")
            errores.extend(e2)
            fecha = request.form.get("fecha", "")
            if errores:
                error = armar_mensaje_error(errores)
            else:
                lote = ingresar_lote(float(cantidad), costo_unitario, fecha)
                flash(f"Lote {lote.id} ingresado: {int(cantidad)} u. x S/. {costo_unitario:.2f}", "success")

        elif accion == "requisitar":
            errores = []
            ok_cant, cantidad, e1 = validar_entero_positivo(request.form.get("cantidad_req", ""), "Cantidad a requisitar")
            errores.extend(e1)
            if errores:
                error = armar_mensaje_error(errores)
            else:
                res = requisicion_materiales(float(cantidad))
                if res.error:
                    error = res.error
                else:
                    resultado = res
                    flash(f"Requisición exitosa: S/. {res.costo_total:.2f}", "success")

    return render_template(
        "inventario/dashboard.html",
        lotes=mp_lotes,
        movimientos=list(reversed(kardex_mp[-50:])),
        resultado=resultado,
        error=error,
        old=request.form,
    )


# =====================================================================
# ORDENES DE TRABAJO
# =====================================================================
@app.route("/ordenes")
def ordenes_listar():
    return render_template("ordenes/listar.html", ordenes=ordenes)


@app.route("/ordenes/nueva", methods=["GET", "POST"])
def ordenes_nueva():
    if request.method == "GET":
        global orden_id_counter
        siguiente = orden_id_counter + 1
        return render_template("ordenes/nueva.html", siguiente_orden=siguiente)

    errores = []
    ok_cliente, cliente, e = validar_texto(request.form.get("cliente", ""), "Cliente", min_len=2, max_len=100)
    errores.extend(e)
    ok_desc, descripcion, e = validar_texto(request.form.get("descripcion", ""), "Descripción", min_len=2, max_len=200)
    errores.extend(e)
    ok_cant, cantidad_unidades, e = validar_entero_positivo(request.form.get("cantidad_unidades", ""), "Cantidad de unidades")
    errores.extend(e)
    ok_hmod, horas_mod, e = validar_decimal(request.form.get("horas_mod", ""), "Horas MOD")
    errores.extend(e)
    ok_th, tarifa_hora, e = validar_decimal(request.form.get("tarifa_hora", ""), "Tarifa por hora")
    errores.extend(e)
    ok_tcif, tasa_cif, e = validar_decimal(request.form.get("tasa_cif", ""), "Tasa CIF")
    errores.extend(e)
    ok_bcif, base_cif_real, e = validar_decimal(request.form.get("base_cif_real", ""), "Base CIF real")
    errores.extend(e)

    if errores:
        return render_template("ordenes/nueva.html", error=armar_mensaje_error(errores),
                               siguiente_orden=orden_id_counter + 1,
                               old=request.form)

    try:
        orden_id_counter += 1
        new_id = orden_id_counter

        orden = OrdenDeTrabajo(
            id=new_id,
            numero_orden=f"OT-{new_id:03d}",
            cliente=cliente,
            descripcion=descripcion,
            cantidad_unidades=int(cantidad_unidades),
            horas_mod=horas_mod,
            tarifa_hora=tarifa_hora,
            tasa_cif=tasa_cif,
            base_cif_real=base_cif_real,
            fecha=date.today().isoformat(),
        )
        orden = calcular_costo_orden(orden)
        ordenes.append(orden)
        flash(f"Orden {orden.numero_orden} creada exitosamente.", "success")
        return redirect(url_for("ordenes_detalle", id=orden.id))

    except (ValueError, TypeError):
        return render_template("ordenes/nueva.html", error="Error inesperado al crear la orden.",
                               siguiente_orden=orden_id_counter)


@app.route("/ordenes/<int:id>")
def ordenes_detalle(id):
    orden = next((o for o in ordenes if o.id == id), None)
    if not orden:
        return "Orden no encontrada", 404
    return render_template("ordenes/detalle.html", orden=orden)


@app.route("/ordenes/<int:id>/materiales", methods=["POST"])
def ordenes_materiales(id):
    orden = next((o for o in ordenes if o.id == id), None)
    if not orden:
        return "Orden no encontrada", 404
    if orden.estado != "abierta":
        flash("La orden está cerrada.", "error")
        return redirect(url_for("ordenes_detalle", id=orden.id))

    errores = []
    ok_cant, cantidad, e = validar_entero_positivo(request.form.get("cantidad", ""), "Cantidad")
    errores.extend(e)
    if errores:
        flash(armar_mensaje_error(errores), "error")
        return redirect(url_for("ordenes_detalle", id=orden.id))

    res = requisicion_materiales(float(cantidad))
    if res.error:
        flash(res.error, "error")
        return redirect(url_for("ordenes_detalle", id=orden.id))
    orden.cmd = res.costo_total
    orden = calcular_costo_orden(orden)
    flash(f"Materiales asignados: S/. {res.costo_total:.2f}", "success")
    return redirect(url_for("ordenes_detalle", id=orden.id))


@app.route("/ordenes/<int:id>/cerrar", methods=["POST"])
def ordenes_cerrar(id):
    orden = next((o for o in ordenes if o.id == id), None)
    if not orden:
        return "Orden no encontrada", 404
    orden.estado = "cerrada"
    flash(f"Orden {orden.numero_orden} cerrada.", "success")
    return redirect(url_for("ordenes_detalle", id=orden.id))


# =====================================================================
# PROCESOS
# =====================================================================
@app.route("/procesos", methods=["GET", "POST"])
def procesos_informe():
    from src.calculos.procesos import calcular_informe
    from src.modelos.proceso import InformeProduccion

    global ultimo_informe
    resultado = None
    error = None

    if request.method == "POST":
        errores = []

        ok_dpto, departamento, e = validar_texto(request.form.get("departamento", ""), "Departamento", min_len=2)
        errores.extend(e)
        ok_per, periodo, e = validar_texto(request.form.get("periodo", ""), "Período", min_len=2)
        errores.extend(e)

        ok_ui, u_iniciales, e = validar_entero(request.form.get("u_iniciales", ""), "U. iniciales")
        errores.extend(e)
        ok_uc, u_comenzadas, e = validar_entero(request.form.get("u_comenzadas", ""), "U. comenzadas")
        errores.extend(e)
        ok_ut, u_terminadas, e = validar_entero(request.form.get("u_terminadas", ""), "U. terminadas")
        errores.extend(e)
        ok_uf, u_finales, e = validar_entero(request.form.get("u_finales", ""), "U. finales")
        errores.extend(e)

        ok_paim, p_avance_inicial_md, e = validar_porcentaje(request.form.get("p_avance_inicial_md", ""), "% Avance inicial MD")
        errores.extend(e)
        ok_paic, p_avance_inicial_conv, e = validar_porcentaje(request.form.get("p_avance_inicial_conv", ""), "% Avance inicial conversión")
        errores.extend(e)
        ok_pafm, p_avance_final_md, e = validar_porcentaje(request.form.get("p_avance_final_md", ""), "% Avance final MD")
        errores.extend(e)
        ok_pafc, p_avance_final_conv, e = validar_porcentaje(request.form.get("p_avance_final_conv", ""), "% Avance final conversión")
        errores.extend(e)

        ok_cim, costo_inicial_md, e = validar_decimal(request.form.get("costo_inicial_md", ""), "Costo inicial MD")
        errores.extend(e)
        ok_cic, costo_inicial_conv, e = validar_decimal(request.form.get("costo_inicial_conv", ""), "Costo inicial conversión")
        errores.extend(e)
        ok_cmp, costo_md_periodo, e = validar_decimal(request.form.get("costo_md_periodo", ""), "Costo MD del período")
        errores.extend(e)
        ok_cmop, costo_mod_periodo, e = validar_decimal(request.form.get("costo_mod_periodo", ""), "Costo MOD del período")
        errores.extend(e)
        ok_ccifp, costo_cif_periodo, e = validar_decimal(request.form.get("costo_cif_periodo", ""), "Costo CIF del período")
        errores.extend(e)

        if errores:
            error = armar_mensaje_error(errores)
        else:
            info = InformeProduccion(
                departamento=departamento,
                periodo=periodo,
                u_iniciales=u_iniciales,
                p_avance_inicial_md=p_avance_inicial_md,
                p_avance_inicial_conv=p_avance_inicial_conv,
                costo_inicial_md=costo_inicial_md,
                costo_inicial_conv=costo_inicial_conv,
                u_comenzadas=u_comenzadas,
                u_terminadas=u_terminadas,
                u_finales=u_finales,
                p_avance_final_md=p_avance_final_md,
                p_avance_final_conv=p_avance_final_conv,
                costo_md_periodo=costo_md_periodo,
                costo_mod_periodo=costo_mod_periodo,
                costo_cif_periodo=costo_cif_periodo,
            )
            info = calcular_informe(info)
            if info.error:
                error = info.error
                flash(info.error, "error")
            else:
                resultado = ultimo_informe = info
                flash("Informe de producción calculado correctamente.", "success")

    return render_template("procesos/informe.html", resultado=resultado, error=error, old=request.form)


# =====================================================================
# ABC — Productos
# =====================================================================
@app.route("/abc")
def abc_index():
    return redirect(url_for("abc_productos"))


@app.route("/abc/productos", methods=["GET", "POST"])
def abc_productos():
    from src.modelos.abc import Producto

    if request.method == "POST":
        nombres = request.form.getlist("nombre[]")
        mods = request.form.getlist("mod[]")
        mds = request.form.getlist("md[]")
        unds = request.form.getlist("unidades[]")
        pvs = request.form.getlist("pv[]")

        productos = []
        errores_globales = []
        for i in range(len(nombres)):
            errores = []
            ok_nom, nombre, e = validar_texto(nombres[i] if i < len(nombres) else "", f"Producto #{i+1} - Nombre",
                                              min_len=2, max_len=100)
            errores.extend(e)
            ok_mod, mod, e = validar_decimal(mods[i] if i < len(mods) else "", f"Producto #{i+1} - MOD")
            errores.extend(e)
            ok_md, md, e = validar_decimal(mds[i] if i < len(mds) else "", f"Producto #{i+1} - MD")
            errores.extend(e)
            ok_und, und, e = validar_entero_positivo(unds[i] if i < len(unds) else "", f"Producto #{i+1} - Unidades")
            errores.extend(e)
            ok_pv, pv, e = validar_decimal(pvs[i] if i < len(pvs) else "", f"Producto #{i+1} - Precio venta")
            errores.extend(e)

            if errores:
                errores_globales.extend(errores)
                continue

            p = Producto(
                nombre=nombre,
                mano_obra_directa=mod,
                materiales_directos=md,
                unidades_producidas=und,
                precio_venta_unitario=pv,
            )
            errores_validar = p.validar()
            if errores_validar:
                errores_globales.extend(errores_validar)
                continue
            productos.append(p)

        if errores_globales:
            flash(armar_mensaje_error(errores_globales), "error")
            return render_template("abc/productos.html", caso=caso_abc,
                                   old_nombres=nombres, old_mods=mods, old_mds=mds,
                                   old_unds=unds, old_pvs=pvs)

        if productos:
            caso_abc.productos = productos
            flash(f"{len(productos)} producto(s) guardado(s).", "success")
        else:
            flash("Debe ingresar al menos un producto válido.", "error")
            return render_template("abc/productos.html", caso=caso_abc,
                                   old_nombres=nombres, old_mods=mods, old_mds=mds,
                                   old_unds=unds, old_pvs=pvs)

        return redirect(url_for("abc_tradicional"))

    return render_template("abc/productos.html", caso=caso_abc)


# =====================================================================
# ABC — Tradicional
# =====================================================================
@app.route("/abc/tradicional", methods=["GET", "POST"])
def abc_tradicional():
    if request.method == "POST":
        errores = []
        ok_cif, cif, e = validar_decimal(request.form.get("cif_estimado", ""), "CIF estimado total")
        errores.extend(e)
        ok_base, base, e = validar_decimal_positivo(request.form.get("base_asignacion", ""), "Base de asignación")
        errores.extend(e)
        ok_org, origen_base, e = validar_texto(request.form.get("origen_base", ""), "Origen de la base",
                                               min_len=2, max_len=200)
        errores.extend(e)

        if errores:
            flash(armar_mensaje_error(errores), "error")
            return render_template("abc/tradicional.html", caso=caso_abc, old=request.form)

        caso_abc.cif_estimado_total = cif
        caso_abc.base_asignacion_tradicional = base
        caso_abc.origen_base = origen_base
        flash("CIF tradicional guardado.", "success")
        return redirect(url_for("abc_actividades"))

    return render_template("abc/tradicional.html", caso=caso_abc)


# =====================================================================
# ABC — Actividades
# =====================================================================
@app.route("/abc/actividades", methods=["GET", "POST"])
def abc_actividades():
    from src.modelos.abc import PartidaCIF

    if request.method == "POST":
        nombres = request.form.getlist("nombre[]")
        costos = request.form.getlist("costo_anual[]")
        impulsores = request.form.getlist("impulsador[]")
        valores = request.form.getlist("vae[]")

        partidas = []
        errores_globales = []
        for i in range(len(nombres)):
            errores = []
            ok_nom, nombre, e = validar_texto(nombres[i] if i < len(nombres) else "", f"Actividad #{i+1} - Nombre",
                                              min_len=2, max_len=100)
            errores.extend(e)
            ok_cost, costo, e = validar_decimal(costos[i] if i < len(costos) else "", f"Actividad #{i+1} - Costo anual")
            errores.extend(e)
            ok_imp, impulsador, e = validar_texto(impulsores[i] if i < len(impulsores) else "", f"Actividad #{i+1} - Impulsador",
                                                  min_len=2, max_len=100)
            errores.extend(e)
            ok_vae, vae, e = validar_decimal_positivo(valores[i] if i < len(valores) else "", f"Actividad #{i+1} - VAE")
            errores.extend(e)

            if errores:
                errores_globales.extend(errores)
                continue

            p = PartidaCIF(
                nombre=nombre,
                costo_anual=costo,
                impulsador=impulsador,
                valor_anual_estimado=vae,
            )
            errores_validar = p.validar()
            if errores_validar:
                errores_globales.extend(errores_validar)
                continue
            partidas.append(p)

        if errores_globales:
            flash(armar_mensaje_error(errores_globales), "error")
            return render_template("abc/actividades.html", caso=caso_abc,
                                   old_nombres=nombres, old_costos=costos,
                                   old_impulsores=impulsores, old_valores=valores)

        if partidas:
            caso_abc.partidas_cif = partidas
            flash(f"{len(partidas)} actividad(es) guardada(s).", "success")
        else:
            flash("Debe ingresar al menos una actividad válida.", "error")
            return render_template("abc/actividades.html", caso=caso_abc,
                                   old_nombres=nombres, old_costos=costos,
                                   old_impulsores=impulsores, old_valores=valores)
        return redirect(url_for("abc_consumos"))

    return render_template("abc/actividades.html", caso=caso_abc)


# =====================================================================
# ABC — Consumos
# =====================================================================
@app.route("/abc/consumos", methods=["GET", "POST"])
def abc_consumos():
    if request.method == "POST":
        consumos = {}
        errores_globales = []
        for producto in caso_abc.productos:
            consumos[producto.nombre] = {}
            for partida in caso_abc.partidas_cif:
                key = f"consumo_{producto.nombre}_{partida.impulsador}"
                ok, valor, e = validar_decimal(request.form.get(key, ""),
                                               f"Consumo {partida.impulsador} - {producto.nombre}")
                if not ok:
                    errores_globales.extend(e)
                consumos[producto.nombre][partida.impulsador] = valor if ok else 0.0

        if errores_globales:
            flash(armar_mensaje_error(errores_globales), "error")
            return render_template("abc/consumos.html", caso=caso_abc, error="; ".join(errores_globales[:5]),
                                   old=request.form)

        caso_abc.consumos = consumos

        from src.calculos.abc import calcular_todo
        errores = calcular_todo(caso_abc)
        if errores:
            flash("; ".join(errores), "error")
            return render_template("abc/consumos.html", caso=caso_abc, error="; ".join(errores))

        flash("Cálculos ABC realizados con éxito.", "success")
        return redirect(url_for("abc_resultados"))

    return render_template("abc/consumos.html", caso=caso_abc)


# =====================================================================
# ABC — Resultados
# =====================================================================
@app.route("/abc/resultados")
def abc_resultados():
    return render_template("abc/resultados.html", caso=caso_abc)


# =====================================================================
# ABC — Cargar caso JOAA
# =====================================================================
@app.route("/abc/cargar-joaa", methods=["POST"])
def abc_cargar_joaa():
    from src.datos.caso_joaa import crear_caso_joaa
    nuevo = crear_caso_joaa()
    caso_abc.nombre = nuevo.nombre
    caso_abc.productos = nuevo.productos
    caso_abc.partidas_cif = nuevo.partidas_cif
    caso_abc.cif_estimado_total = nuevo.cif_estimado_total
    caso_abc.base_asignacion_tradicional = nuevo.base_asignacion_tradicional
    caso_abc.tasa_tradicional = nuevo.tasa_tradicional
    caso_abc.origen_base = nuevo.origen_base
    caso_abc.consumos = nuevo.consumos

    from src.calculos.abc import calcular_todo
    calcular_todo(caso_abc)

    flash("Caso JOAA cargado con todos los datos de ejemplo.", "success")
    return redirect(url_for("abc_resultados"))


# =====================================================================
# ABC — Exportar CSV
# =====================================================================
@app.route("/abc/exportar-csv")
def abc_exportar_csv():
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Producto", "Metodo", "MaterialesDirectos", "ManoObraDirecta",
                     "CIFA", "CostoTotal", "CostoUnitario", "PrecioVenta", "Margen"])

    for p in caso_abc.productos:
        writer.writerow([p.nombre, "Tradicional",
                         p.materiales_directos, p.mano_obra_directa,
                         round(p.cifa_tradicional, 2),
                         round(p.costo_total_tradicional, 2),
                         round(p.costo_unitario_tradicional, 2),
                         p.precio_venta_unitario,
                         round(p.margen_rentabilidad_tradicional, 2)])
        writer.writerow([p.nombre, "ABC",
                         p.materiales_directos, p.mano_obra_directa,
                         round(p.cifa_abc, 2),
                         round(p.costo_total_abc, 2),
                         round(p.costo_unitario_abc, 2),
                         p.precio_venta_unitario,
                         round(p.margen_rentabilidad_abc, 2)])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=resultados_abc.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True)
