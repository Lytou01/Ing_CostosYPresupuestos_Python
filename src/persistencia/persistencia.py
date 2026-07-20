import json
import os
from ..modelos.modelos import Caso, Producto, PartidaCIF


def guardar_caso(caso: Caso, ruta: str):
    data = {
        "nombre": caso.nombre,
        "cif_estimado_total": caso.cif_estimado_total,
        "base_asignacion_tradicional": caso.base_asignacion_tradicional,
        "origen_base": caso.origen_base,
        "productos": [
            {
                "nombre": p.nombre,
                "mano_obra_directa": p.mano_obra_directa,
                "materiales_directos": p.materiales_directos,
                "unidades_producidas": p.unidades_producidas,
                "precio_venta_unitario": p.precio_venta_unitario,
            }
            for p in caso.productos
        ],
        "partidas_cif": [
            {
                "nombre": p.nombre,
                "costo_anual": p.costo_anual,
                "impulsador": p.impulsador,
                "valor_anual_estimado": p.valor_anual_estimado,
            }
            for p in caso.partidas_cif
        ],
        "consumos": caso.consumos,
    }
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cargar_caso(ruta: str) -> Caso:
    with open(ruta, "r", encoding="utf-8") as f:
        data = json.load(f)

    productos = [
        Producto(
            nombre=p["nombre"],
            mano_obra_directa=p["mano_obra_directa"],
            materiales_directos=p["materiales_directos"],
            unidades_producidas=p["unidades_producidas"],
            precio_venta_unitario=p["precio_venta_unitario"],
        )
        for p in data["productos"]
    ]

    partidas = [
        PartidaCIF(
            nombre=p["nombre"],
            costo_anual=p["costo_anual"],
            impulsador=p["impulsador"],
            valor_anual_estimado=p["valor_anual_estimado"],
        )
        for p in data["partidas_cif"]
    ]

    caso = Caso(
        nombre=data["nombre"],
        productos=productos,
        partidas_cif=partidas,
        cif_estimado_total=data["cif_estimado_total"],
        base_asignacion_tradicional=data["base_asignacion_tradicional"],
        origen_base=data.get("origen_base", ""),
        consumos=data["consumos"],
    )

    return caso