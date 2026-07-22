from ..modelos.orden_trabajo import OrdenDeTrabajo


def calcular_costo_orden(orden: OrdenDeTrabajo) -> OrdenDeTrabajo:
    orden.mod = orden.horas_mod * orden.tarifa_hora
    orden.cif_aplicado = orden.tasa_cif * orden.base_cif_real
    orden.costo_total = orden.cmd + orden.mod + orden.cif_aplicado
    if orden.cantidad_unidades > 0:
        orden.costo_unitario = orden.costo_total / orden.cantidad_unidades
    return orden
