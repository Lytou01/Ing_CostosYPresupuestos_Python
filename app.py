from datetime import date
from io import StringIO
import csv

from flask import Flask, render_template, request, redirect, url_for, flash, Response

from src.estado import caso_abc, mp_lotes, kardex_mp, ordenes, orden_id_counter, ultimo_informe
from src.calculos.inventario import ingresar_lote, requisicion_materiales
from src.calculos.ordenes import calcular_costo_orden
from src.modelos.orden_trabajo import OrdenDeTrabajo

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
            try:
                cantidad = float(request.form.get("cantidad", "0"))
                costo_unitario = float(request.form.get("costo_unitario", "0"))
                fecha = request.form.get("fecha", "")
                if cantidad <= 0:
                    raise ValueError
                lote = ingresar_lote(cantidad, costo_unitario, fecha)
                flash(f"Lote {lote.id} ingresado: {cantidad} u. x S/. {costo_unitario:.2f}", "success")
            except (ValueError, TypeError):
                error = "Ingrese valores numéricos válidos (cantidad > 0)."

        elif accion == "requisitar":
            try:
                cantidad = float(request.form.get("cantidad_req", "0"))
                if cantidad <= 0:
                    raise ValueError
                res = requisicion_materiales(cantidad)
                if res.error:
                    error = res.error
                else:
                    resultado = res
                    flash(f"Requisición exitosa: S/. {res.costo_total:.2f}", "success")
            except (ValueError, TypeError):
                error = "Ingrese un valor numérico válido."

    return render_template(
        "inventario/dashboard.html",
        lotes=mp_lotes,
        movimientos=list(reversed(kardex_mp[-50:])),
        resultado=resultado,
        error=error,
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
        return render_template("ordenes/nueva.html")

    try:
        global orden_id_counter
        orden_id_counter += 1
        new_id = orden_id_counter

        orden = OrdenDeTrabajo(
            id=new_id,
            numero_orden=request.form.get("numero_orden", f"OT-{new_id:03d}"),
            cliente=request.form.get("cliente", ""),
            descripcion=request.form.get("descripcion", ""),
            cantidad_unidades=int(request.form.get("cantidad_unidades", "0")),
            horas_mod=float(request.form.get("horas_mod", "0")),
            tarifa_hora=float(request.form.get("tarifa_hora", "0")),
            tasa_cif=float(request.form.get("tasa_cif", "0")),
            base_cif_real=float(request.form.get("base_cif_real", "0")),
            fecha=date.today().isoformat(),
        )
        if orden.cantidad_unidades <= 0:
            raise ValueError

        orden = calcular_costo_orden(orden)
        ordenes.append(orden)
        flash(f"Orden {orden.numero_orden} creada exitosamente.", "success")
        return redirect(url_for("ordenes_detalle", id=orden.id))

    except (ValueError, TypeError):
        return render_template("ordenes/nueva.html", error="Verifique los datos ingresados.")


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

    try:
        cantidad = float(request.form.get("cantidad", "0"))
        if cantidad <= 0:
            raise ValueError
        res = requisicion_materiales(cantidad)
        if res.error:
            flash(res.error, "error")
            return redirect(url_for("ordenes_detalle", id=orden.id))
        orden.cmd = res.costo_total
        orden = calcular_costo_orden(orden)
        flash(f"Materiales asignados: S/. {res.costo_total:.2f}", "success")
        return redirect(url_for("ordenes_detalle", id=orden.id))
    except (ValueError, TypeError):
        flash("Ingrese una cantidad válida.", "error")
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
        try:
            info = InformeProduccion(
                departamento=request.form.get("departamento", ""),
                periodo=request.form.get("periodo", ""),
                u_iniciales=int(request.form.get("u_iniciales", "0")),
                p_avance_inicial_md=float(request.form.get("p_avance_inicial_md", "0")),
                p_avance_inicial_conv=float(request.form.get("p_avance_inicial_conv", "0")),
                costo_inicial_md=float(request.form.get("costo_inicial_md", "0")),
                costo_inicial_conv=float(request.form.get("costo_inicial_conv", "0")),
                u_comenzadas=int(request.form.get("u_comenzadas", "0")),
                u_terminadas=int(request.form.get("u_terminadas", "0")),
                u_finales=int(request.form.get("u_finales", "0")),
                p_avance_final_md=float(request.form.get("p_avance_final_md", "0")),
                p_avance_final_conv=float(request.form.get("p_avance_final_conv", "0")),
                costo_md_periodo=float(request.form.get("costo_md_periodo", "0")),
                costo_mod_periodo=float(request.form.get("costo_mod_periodo", "0")),
                costo_cif_periodo=float(request.form.get("costo_cif_periodo", "0")),
            )
            info = calcular_informe(info)
            if info.error:
                error = info.error
                flash(info.error, "error")
            else:
                resultado = ultimo_informe = info
                flash("Informe de producción calculado correctamente.", "success")
        except (ValueError, TypeError):
            error = "Verifique los valores ingresados (números válidos)."

    return render_template("procesos/informe.html", resultado=resultado, error=error)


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
        for i in range(len(nombres)):
            try:
                productos.append(Producto(
                    nombre=nombres[i].strip(),
                    mano_obra_directa=float(mods[i] or 0),
                    materiales_directos=float(mds[i] or 0),
                    unidades_producidas=int(unds[i] or 0),
                    precio_venta_unitario=float(pvs[i] or 0),
                ))
            except (ValueError, IndexError):
                pass

        if productos:
            caso_abc.productos = productos
            flash(f"{len(productos)} producto(s) guardado(s).", "success")
        else:
            flash("Debe ingresar al menos un producto válido.", "error")
            return render_template("abc/productos.html", caso=caso_abc)

        return redirect(url_for("abc_tradicional"))

    return render_template("abc/productos.html", caso=caso_abc)


# =====================================================================
# ABC — Tradicional
# =====================================================================
@app.route("/abc/tradicional", methods=["GET", "POST"])
def abc_tradicional():
    if request.method == "POST":
        try:
            cif = float(request.form.get("cif_estimado", "0"))
            base = float(request.form.get("base_asignacion", "0"))
            if cif < 0 or base <= 0:
                raise ValueError
            caso_abc.cif_estimado_total = cif
            caso_abc.base_asignacion_tradicional = base
            caso_abc.origen_base = request.form.get("origen_base", "")
            flash("CIF tradicional guardado.", "success")
        except (ValueError, TypeError):
            flash("Verifique los valores (CIF ≥ 0, base > 0).", "error")
            return render_template("abc/tradicional.html", caso=caso_abc)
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
        for i in range(len(nombres)):
            try:
                partidas.append(PartidaCIF(
                    nombre=nombres[i].strip(),
                    costo_anual=float(costos[i] or 0),
                    impulsador=impulsores[i].strip(),
                    valor_anual_estimado=float(valores[i] or 0),
                ))
            except (ValueError, IndexError):
                pass

        if partidas:
            caso_abc.partidas_cif = partidas
            flash(f"{len(partidas)} actividad(es) guardada(s).", "success")
        else:
            flash("Debe ingresar al menos una actividad válida.", "error")
            return render_template("abc/actividades.html", caso=caso_abc)
        return redirect(url_for("abc_consumos"))

    return render_template("abc/actividades.html", caso=caso_abc)


# =====================================================================
# ABC — Consumos
# =====================================================================
@app.route("/abc/consumos", methods=["GET", "POST"])
def abc_consumos():
    if request.method == "POST":
        consumos = {}
        for producto in caso_abc.productos:
            consumos[producto.nombre] = {}
            for partida in caso_abc.partidas_cif:
                key = f"consumo_{producto.nombre}_{partida.impulsador}"
                try:
                    consumos[producto.nombre][partida.impulsador] = float(request.form.get(key, "0"))
                except (ValueError, TypeError):
                    consumos[producto.nombre][partida.impulsador] = 0.0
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
