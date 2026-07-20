from ..modelos.modelos import Caso, Producto, PartidaCIF


def crear_caso_joaa() -> Caso:
    pala = Producto(
        nombre="Pala modelo 350",
        mano_obra_directa=91800.0,
        materiales_directos=153000.0,
        unidades_producidas=85000,
        precio_venta_unitario=9.0,
    )
    podadora = Producto(
        nombre="Podadora modelo 600",
        mano_obra_directa=12000.0,
        materiales_directos=48000.0,
        unidades_producidas=800,
        precio_venta_unitario=300.0,
    )

    p1 = PartidaCIF(
        nombre="Costos de preparacion", costo_anual=4000000.0,
        impulsador="Numero de preparaciones", valor_anual_estimado=1000.0,
    )
    p2 = PartidaCIF(
        nombre="Costos de manejo de material", costo_anual=2000000.0,
        impulsador="Requisiciones de materiales", valor_anual_estimado=2000.0,
    )
    p3 = PartidaCIF(
        nombre="Depreciacion del equipo", costo_anual=10000000.0,
        impulsador="Horas maquina", valor_anual_estimado=20000.0,
    )
    p4 = PartidaCIF(
        nombre="Otros", costo_anual=24000000.0,
        impulsador="Puntos de trabajo", valor_anual_estimado=3000.0,
    )

    consumos = {
        "Pala modelo 350": {
            "Numero de preparaciones": 2.0,
            "Requisiciones de materiales": 3.0,
            "Horas maquina": 40.0,
            "Puntos de trabajo": 1.0,
        },
        "Podadora modelo 600": {
            "Numero de preparaciones": 5.0,
            "Requisiciones de materiales": 50.0,
            "Horas maquina": 100.0,
            "Puntos de trabajo": 15.0,
        },
    }

    caso = Caso(
        nombre="Caso empresa JOAA",
        productos=[pala, podadora],
        partidas_cif=[p1, p2, p3, p4],
        cif_estimado_total=40000000.0,
        base_asignacion_tradicional=8000000.0,
        origen_base="Mano de obra directa estimada total",
        consumos=consumos,
    )

    return caso