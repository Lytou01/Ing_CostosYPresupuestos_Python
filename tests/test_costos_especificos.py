import pytest


@pytest.fixture(autouse=True)
def reset_state():
    from src.estado import caso_abc, mp_lotes, kardex_mp, ordenes, orden_id_counter, ultimo_informe
    from src.modelos.abc import Caso
    caso_abc.nombre = "Nuevo caso"
    caso_abc.productos = []
    caso_abc.partidas_cif = []
    caso_abc.cif_estimado_total = 0.0
    caso_abc.base_asignacion_tradicional = 0.0
    caso_abc.tasa_tradicional = 0.0
    caso_abc.origen_base = ""
    caso_abc.consumos = {}
    mp_lotes.clear()
    kardex_mp.clear()
    ordenes.clear()
    orden_id_counter = 0
    ultimo_informe = None


@pytest.fixture
def client():
    from app import app
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


# =====================================================================
# FASE 1 — VERIFICACION DE VALIDACIONES ESTRICTAS
# =====================================================================

class TestFase1_Validaciones:

    # --- No-Negatividad: Ordenes ---
    @pytest.mark.parametrize("field,value", [
        ("horas_mod", "-5"),
        ("tarifa_hora", "-10"),
        ("tasa_cif", "-1"),
        ("base_cif_real", "-100"),
        ("cantidad_unidades", "-1"),
    ])
    def test_ordenes_rechaza_negativos(self, client, field, value):
        data = {
            "cliente": "Test SA",
            "descripcion": "Producto de prueba",
            "cantidad_unidades": "10",
            "horas_mod": "10",
            "tarifa_hora": "25",
            "tasa_cif": "10",
            "base_cif_real": "100",
        }
        data[field] = value
        resp = client.post("/ordenes/nueva", data=data, follow_redirects=True)
        assert resp.status_code == 200
        assert b"error" in resp.data.lower() or b"campo" in resp.data.lower()

    # --- Ordenes: cliente numerico ---
    def test_ordenes_rechaza_cliente_numerico(self, client):
        resp = client.post("/ordenes/nueva", data={
            "cliente": "12345",
            "descripcion": "Producto X",
            "cantidad_unidades": "10",
            "horas_mod": "10",
            "tarifa_hora": "25",
            "tasa_cif": "10",
            "base_cif_real": "100",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"error" in resp.data.lower() or b"no puede contener solo n" in resp.data.lower()

    # --- Ordenes: cliente muy corto ---
    def test_ordenes_rechaza_cliente_corto(self, client):
        resp = client.post("/ordenes/nueva", data={
            "cliente": "A",
            "descripcion": "Producto X",
            "cantidad_unidades": "10",
            "horas_mod": "10",
            "tarifa_hora": "25",
            "tasa_cif": "10",
            "base_cif_real": "100",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"error" in resp.data.lower() or b"caracter" in resp.data.lower()

    # --- Ordenes: descripcion vacia ---
    def test_ordenes_rechaza_descripcion_vacia(self, client):
        resp = client.post("/ordenes/nueva", data={
            "cliente": "Cliente Válido",
            "descripcion": "",
            "cantidad_unidades": "10",
            "horas_mod": "10",
            "tarifa_hora": "25",
            "tasa_cif": "10",
            "base_cif_real": "100",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"error" in resp.data.lower() or b"obligatorio" in resp.data.lower()

    # --- Ordenes: unidades con decimal ---
    def test_ordenes_rechaza_unidades_decimal(self, client):
        resp = client.post("/ordenes/nueva", data={
            "cliente": "Cliente Válido",
            "descripcion": "Producto X",
            "cantidad_unidades": "10.5",
            "horas_mod": "10",
            "tarifa_hora": "25",
            "tasa_cif": "10",
            "base_cif_real": "100",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no acepta decimales" in resp.data.lower()

    # --- Ordenes /materiales: cantidad decimal ---
    def test_ordenes_materiales_rechaza_cantidad_decimal(self, client):
        from src.estado import ordenes, orden_id_counter
        from src.modelos.orden_trabajo import OrdenDeTrabajo
        from src.calculos.ordenes import calcular_costo_orden
        orden_id_counter += 1
        o = OrdenDeTrabajo(id=orden_id_counter, numero_orden="OT-001",
                           cliente="Test", descripcion="X",
                           cantidad_unidades=10,
                           horas_mod=0, tarifa_hora=0, tasa_cif=0, base_cif_real=0)
        ordenes.append(calcular_costo_orden(o))

        resp = client.post(f"/ordenes/{o.id}/materiales", data={"cantidad": "5.7"},
                           follow_redirects=True)
        assert resp.status_code == 200
        assert b"no acepta decimales" in resp.data.lower()

    # --- No-Negatividad: Procesos ---
    @pytest.mark.parametrize("field,value", [
        ("u_iniciales", "-1"),
        ("u_comenzadas", "-5"),
        ("costo_md_periodo", "-5000"),
        ("costo_mod_periodo", "-100"),
        ("costo_cif_periodo", "-200"),
        ("costo_inicial_md", "-1000"),
        ("costo_inicial_conv", "-500"),
    ])
    def test_procesos_rechaza_negativos(self, client, field, value):
        data = {
            "departamento": "Departamento 1", "periodo": "Enero 2025",
            "u_iniciales": "100", "p_avance_inicial_md": "50", "p_avance_inicial_conv": "50",
            "costo_inicial_md": "5000", "costo_inicial_conv": "3000",
            "u_comenzadas": "200", "u_terminadas": "250", "u_finales": "50",
            "p_avance_final_md": "100", "p_avance_final_conv": "80",
            "costo_md_periodo": "10000", "costo_mod_periodo": "8000", "costo_cif_periodo": "4000",
        }
        data[field] = value
        resp = client.post("/procesos", data=data, follow_redirects=True)
        assert resp.status_code == 200
        body = resp.data.decode().lower()
        assert "error" in body or "campo" in body

    # --- Procesos: departamento vacio ---
    def test_procesos_rechaza_departamento_vacio(self, client):
        data = {
            "departamento": "", "periodo": "Ene",
            "u_iniciales": "100", "p_avance_inicial_md": "0", "p_avance_inicial_conv": "0",
            "costo_inicial_md": "0", "costo_inicial_conv": "0",
            "u_comenzadas": "100", "u_terminadas": "150", "u_finales": "50",
            "p_avance_final_md": "100", "p_avance_final_conv": "50",
            "costo_md_periodo": "10000", "costo_mod_periodo": "5000", "costo_cif_periodo": "3000",
        }
        resp = client.post("/procesos", data=data, follow_redirects=True)
        assert resp.status_code == 200
        assert b"error" in resp.data.lower() or b"obligatorio" in resp.data.lower()

    # --- Procesos: unidades con decimal ---
    def test_procesos_rechaza_unidades_decimal(self, client):
        data = {
            "departamento": "D1", "periodo": "Ene",
            "u_iniciales": "100.5", "p_avance_inicial_md": "0", "p_avance_inicial_conv": "0",
            "costo_inicial_md": "0", "costo_inicial_conv": "0",
            "u_comenzadas": "100", "u_terminadas": "150", "u_finales": "50",
            "p_avance_final_md": "100", "p_avance_final_conv": "50",
            "costo_md_periodo": "10000", "costo_mod_periodo": "5000", "costo_cif_periodo": "3000",
        }
        resp = client.post("/procesos", data=data, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no acepta decimales" in resp.data.lower() or b"error" in resp.data.lower()

    # --- No-Negatividad: ABC Productos ---
    @pytest.mark.parametrize("field,value", [
        ("mod[]", "-100"),
        ("md[]", "-200"),
        ("pv[]", "-50"),
    ])
    def test_abc_productos_rechaza_negativos(self, client, field, value):
        data = {
            "nombre[]": "Producto X",
            "mod[]": "100",
            "md[]": "200",
            "unidades[]": "10",
            "pv[]": "50",
        }
        data[field] = value
        resp = client.post("/abc/productos", data=data, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no puede ser negativo" in resp.data.lower()

    # --- ABC Productos: nombre numerico ---
    def test_abc_productos_rechaza_nombre_numerico(self, client):
        resp = client.post("/abc/productos", data={
            "nombre[]": "12345",
            "mod[]": "100",
            "md[]": "200",
            "unidades[]": "10",
            "pv[]": "50",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no puede contener solo n" in resp.data.lower()

    # --- ABC Productos: unidades con decimal ---
    def test_abc_productos_rechaza_unidades_decimal(self, client):
        resp = client.post("/abc/productos", data={
            "nombre[]": "Producto X",
            "mod[]": "100",
            "md[]": "200",
            "unidades[]": "10.5",
            "pv[]": "50",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no acepta decimales" in resp.data.lower()

    # --- ABC Actividades: costo negativo ---
    def test_abc_actividades_rechaza_costo_negativo(self, client):
        resp = client.post("/abc/actividades", data={
            "nombre[]": "Actividad X",
            "costo_anual[]": "-9999",
            "impulsador[]": "Horas",
            "vae[]": "1000",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no puede ser negativo" in resp.data.lower()

    # --- ABC Actividades: nombre corto ---
    def test_abc_actividades_rechaza_nombre_corto(self, client):
        resp = client.post("/abc/actividades", data={
            "nombre[]": "X",
            "costo_anual[]": "5000",
            "impulsador[]": "Horas",
            "vae[]": "1000",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"al menos 2" in resp.data.lower()

    # --- Porcentajes fuera de rango 0-100 ---
    @pytest.mark.parametrize("field,value", [
        ("p_avance_final_md", "150"),
        ("p_avance_final_md", "-10"),
        ("p_avance_final_conv", "200"),
        ("p_avance_final_conv", "-5"),
    ])
    def test_procesos_rechaza_porcentaje_fuera_rango(self, client, field, value):
        data = {
            "departamento": "D1", "periodo": "Ene",
            "u_iniciales": "100", "p_avance_inicial_md": "50", "p_avance_inicial_conv": "50",
            "costo_inicial_md": "5000", "costo_inicial_conv": "3000",
            "u_comenzadas": "200", "u_terminadas": "250", "u_finales": "50",
            "p_avance_final_md": "100", "p_avance_final_conv": "80",
            "costo_md_periodo": "10000", "costo_mod_periodo": "8000", "costo_cif_periodo": "4000",
        }
        data[field] = value
        resp = client.post("/procesos", data=data, follow_redirects=True)
        assert resp.status_code == 200
        assert b"debe estar entre 0" in resp.data.lower()

    # --- Ecuacion de Flujo Fisico ---
    def test_procesos_rechaza_flujo_no_cuadra(self, client):
        data = {
            "departamento": "D1", "periodo": "Ene",
            "u_iniciales": "100", "p_avance_inicial_md": "0", "p_avance_inicial_conv": "0",
            "costo_inicial_md": "0", "costo_inicial_conv": "0",
            "u_comenzadas": "100",
            "u_terminadas": "150",
            "u_finales": "100",
            "p_avance_final_md": "100", "p_avance_final_conv": "50",
            "costo_md_periodo": "50000", "costo_mod_periodo": "30000", "costo_cif_periodo": "20000",
        }
        resp = client.post("/procesos", data=data, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no cuadran" in resp.data.lower()

    # --- Division por Cero: VAE=0 ---
    def test_abc_actividades_rechaza_vae_cero(self, client):
        resp = client.post("/abc/actividades", data={
            "nombre[]": "Act X",
            "costo_anual[]": "5000",
            "impulsador[]": "Horas",
            "vae[]": "0",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"mayor a 0" in resp.data.lower()

    # --- Division por Cero: Base Tradicional=0 ---
    def test_abc_tradicional_rechaza_base_cero(self, client):
        resp = client.post("/abc/tradicional", data={
            "cif_estimado": "50000",
            "base_asignacion": "0",
            "origen_base": "Mano de obra directa",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"mayor a 0" in resp.data.lower()

    # --- ABC Tradicional: origen vacio ---
    def test_abc_tradicional_rechaza_origen_vacio(self, client):
        resp = client.post("/abc/tradicional", data={
            "cif_estimado": "50000",
            "base_asignacion": "1000",
            "origen_base": "",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"obligatorio" in resp.data.lower()

    # --- ABC Producto con nombre vacio ---
    def test_abc_producto_nombre_vacio(self, client):
        resp = client.post("/abc/productos", data={
            "nombre[]": "  ",
            "mod[]": "100",
            "md[]": "200",
            "unidades[]": "10",
            "pv[]": "50",
        }, follow_redirects=True)
        assert resp.status_code == 200
        from src.estado import caso_abc
        assert len(caso_abc.productos) == 0

    # --- ABC Actividad con impulsador vacio ---
    def test_abc_actividad_impulsador_vacio(self, client):
        resp = client.post("/abc/actividades", data={
            "nombre[]": "Act X",
            "costo_anual[]": "5000",
            "impulsador[]": "  ",
            "vae[]": "100",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"obligatorio" in resp.data.lower()

    # --- Inventario: cantidad decimal en ingreso ---
    def test_inventario_rechaza_cantidad_decimal(self, client):
        resp = client.post("/inventario", data={
            "accion": "ingresar",
            "cantidad": "10.5",
            "costo_unitario": "5",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no acepta decimales" in resp.data.lower()

    # --- Inventario: cantidad decimal en requisicion ---
    def test_inventario_rechaza_requisicion_decimal(self, client):
        resp = client.post("/inventario", data={
            "accion": "requisitar",
            "cantidad_req": "5.5",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"no acepta decimales" in resp.data.lower()


# =====================================================================
# FASE 2 — VERIFICACION EXACTA DE METODOS DE CALCULO
# =====================================================================

class TestFase2_Calculos:

    def test_orden_costo_primo(self):
        from src.modelos.orden_trabajo import OrdenDeTrabajo
        from src.calculos.ordenes import calcular_costo_orden
        orden = OrdenDeTrabajo(
            id=1, numero_orden="OT-001", cliente="Test",
            descripcion="Prod X", cantidad_unidades=100,
            cmd=400.0, horas_mod=200, tarifa_hora=25,
            tasa_cif=10, base_cif_real=6000,
        )
        orden = calcular_costo_orden(orden)
        assert orden.mod == 200 * 25 == 5000
        assert orden.cmd + orden.mod == 5400

    def test_orden_cif_aplicado(self):
        from src.modelos.orden_trabajo import OrdenDeTrabajo
        from src.calculos.ordenes import calcular_costo_orden
        orden = OrdenDeTrabajo(
            id=1, numero_orden="OT-001", cliente="Test",
            descripcion="Prod X", cantidad_unidades=100,
            cmd=0, horas_mod=0, tarifa_hora=0,
            tasa_cif=10, base_cif_real=6000,
        )
        orden = calcular_costo_orden(orden)
        assert orden.cif_aplicado == 60000

    def test_orden_costo_total(self):
        from src.modelos.orden_trabajo import OrdenDeTrabajo
        from src.calculos.ordenes import calcular_costo_orden
        orden = OrdenDeTrabajo(
            id=1, numero_orden="OT-001", cliente="Test",
            descripcion="Prod X", cantidad_unidades=100,
            cmd=400.0, horas_mod=200, tarifa_hora=25,
            tasa_cif=10, base_cif_real=6000,
        )
        orden = calcular_costo_orden(orden)
        esperado = 400 + 5000 + 60000
        assert orden.costo_total == esperado
        assert orden.costo_unitario == esperado / 100

    def test_procesos_unidades_equivalentes(self):
        from src.modelos.proceso import InformeProduccion
        from src.calculos.procesos import calcular_informe
        info = InformeProduccion(
            departamento="D1", periodo="Test",
            u_iniciales=500, u_comenzadas=2000,
            u_terminadas=2100, u_finales=400,
            p_avance_final_md=100, p_avance_final_conv=50,
            costo_inicial_md=15000, costo_inicial_conv=8000,
            costo_md_periodo=50000, costo_mod_periodo=30000, costo_cif_periodo=20000,
        )
        r = calcular_informe(info)
        assert r.prod_equivalente_md == 2500
        assert r.prod_equivalente_conv == 2300

    def test_procesos_costo_unitario(self):
        from src.modelos.proceso import InformeProduccion
        from src.calculos.procesos import calcular_informe
        info = InformeProduccion(
            departamento="D1", periodo="Test",
            u_iniciales=500, u_comenzadas=2000,
            u_terminadas=2100, u_finales=400,
            p_avance_final_md=100, p_avance_final_conv=50,
            costo_inicial_md=15000, costo_inicial_conv=8000,
            costo_md_periodo=50000, costo_mod_periodo=30000, costo_cif_periodo=20000,
        )
        r = calcular_informe(info)
        assert abs(r.costo_unitario_md - 26.0) < 0.001
        assert abs(r.costo_unitario_conv - 58000/2300) < 0.001

    def test_procesos_cuadre_monetario(self):
        from src.modelos.proceso import InformeProduccion
        from src.calculos.procesos import calcular_informe
        info = InformeProduccion(
            departamento="D1", periodo="Test",
            u_iniciales=500, u_comenzadas=2000,
            u_terminadas=2100, u_finales=400,
            p_avance_final_md=100, p_avance_final_conv=50,
            costo_inicial_md=15000, costo_inicial_conv=8000,
            costo_md_periodo=50000, costo_mod_periodo=30000, costo_cif_periodo=20000,
        )
        r = calcular_informe(info)
        a_costear = 15000+8000+50000+30000+20000
        contabilizado = r.costo_terminadas + r.costo_finales
        assert abs(a_costear - contabilizado) < 0.01

    def test_abc_tasa_actividad(self):
        from src.modelos.abc import PartidaCIF
        p = PartidaCIF(nombre="Prep", costo_anual=4000000.0,
                       impulsador="Prep", valor_anual_estimado=1000.0)
        p.calcular_costo_por_unidad()
        assert p.costo_por_unidad_impulsador == 4000.0

    def test_abc_asignacion_productos(self):
        from src.calculos.abc import calcular_todo
        from src.datos.caso_joaa import crear_caso_joaa
        caso = crear_caso_joaa()
        calcular_todo(caso)
        assert abs(caso.productos[0].cifa_abc - 39000) < 1
        assert abs(caso.productos[1].cifa_abc - 240000) < 1

    def test_abc_cero_residuos(self):
        from src.modelos.abc import Caso, Producto, PartidaCIF
        from src.calculos.abc import calcular_costeo_abc
        caso = Caso(nombre="Zero")
        caso.productos = [
            Producto(nombre="A", unidades_producidas=1, precio_venta_unitario=100),
            Producto(nombre="B", unidades_producidas=1, precio_venta_unitario=100),
        ]
        bolsa = 40000000.0
        caso.partidas_cif = [
            PartidaCIF(nombre="U", costo_anual=bolsa,
                       impulsador="H", valor_anual_estimado=1000.0),
        ]
        caso.consumos = {"A": {"H": 300.0}, "B": {"H": 700.0}}
        calcular_costeo_abc(caso)
        assert abs(sum(p.cifa_abc for p in caso.productos) - bolsa) < 0.01

    def test_abc_tasa_tradicional(self):
        from src.modelos.abc import Caso
        caso = Caso(nombre="T")
        caso.cif_estimado_total = 40000000.0
        caso.base_asignacion_tradicional = 8000000.0
        caso.calcular_tasa_tradicional()
        assert caso.tasa_tradicional == 5.0

    def test_abc_cifa_tradicional(self):
        from src.calculos.abc import calcular_todo
        from src.datos.caso_joaa import crear_caso_joaa
        caso = crear_caso_joaa()
        calcular_todo(caso)
        p1, p2 = caso.productos[0], caso.productos[1]
        assert abs(p1.cifa_tradicional - 459000) < 1
        assert abs(p1.costo_total_tradicional - 703800) < 1
        assert abs(p2.cifa_tradicional - 60000) < 1


# =====================================================================
# FASE 3 — No-regresion
# =====================================================================

class TestFase3_NoRegresion:

    def test_flujo_fisico_cuadra_ok(self, client):
        resp = client.post("/procesos", data={
            "departamento": "D1", "periodo": "Ene",
            "u_iniciales": "500", "p_avance_inicial_md": "60", "p_avance_inicial_conv": "40",
            "costo_inicial_md": "15000", "costo_inicial_conv": "8000",
            "u_comenzadas": "2000", "u_terminadas": "2100", "u_finales": "400",
            "p_avance_final_md": "100", "p_avance_final_conv": "50",
            "costo_md_periodo": "50000", "costo_mod_periodo": "30000", "costo_cif_periodo": "20000",
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b"Las unidades cuadran" in resp.data

    def test_abc_cargar_joaa_ok(self, client):
        resp = client.post("/abc/cargar-joaa", follow_redirects=True)
        assert resp.status_code == 200
        body = resp.data.decode()
        assert "Pala modelo 350" in body
        assert "Podadora modelo 600" in body
