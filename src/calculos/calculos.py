from ..modelos.modelos import Caso, Producto


def calcular_costeo_tradicional(caso: Caso):
    caso.calcular_tasa_tradicional()
    for producto in caso.productos:
        producto.cifa_tradicional = producto.mano_obra_directa * caso.tasa_tradicional
        producto.costo_total_tradicional = (
            producto.materiales_directos
            + producto.mano_obra_directa
            + producto.cifa_tradicional
        )
        if producto.unidades_producidas > 0:
            producto.costo_unitario_tradicional = (
                producto.costo_total_tradicional / producto.unidades_producidas
            )
        else:
            producto.costo_unitario_tradicional = 0.0
        producto.margen_rentabilidad_tradicional = (
            producto.precio_venta_unitario - producto.costo_unitario_tradicional
        )


def calcular_costeo_abc(caso: Caso):
    for partida in caso.partidas_cif:
        partida.calcular_costo_por_unidad()

    for producto in caso.productos:
        cifa_abc = 0.0
        consumos_producto = caso.consumos.get(producto.nombre, {})
        for partida in caso.partidas_cif:
            consumo = consumos_producto.get(partida.impulsador, 0.0)
            cifa_abc += consumo * partida.costo_por_unidad_impulsador
        producto.cifa_abc = cifa_abc
        producto.costo_total_abc = (
            producto.materiales_directos
            + producto.mano_obra_directa
            + producto.cifa_abc
        )
        if producto.unidades_producidas > 0:
            producto.costo_unitario_abc = (
                producto.costo_total_abc / producto.unidades_producidas
            )
        else:
            producto.costo_unitario_abc = 0.0
        producto.margen_rentabilidad_abc = (
            producto.precio_venta_unitario - producto.costo_unitario_abc
        )


def calcular_todo(caso: Caso) -> list[str]:
    errores = caso.validar()
    if errores:
        return errores
    calcular_costeo_tradicional(caso)
    calcular_costeo_abc(caso)
    return []