from ..modelos.proceso import InformeProduccion


def calcular_informe(info: InformeProduccion) -> InformeProduccion:
    # Paso 1: Flujo fisico
    u_por_costear = info.u_iniciales + info.u_comenzadas
    u_costeadas = info.u_terminadas + info.u_finales

    if u_por_costear != u_costeadas:
        info.error = (
            f"Las unidades no cuadran. Por costear: {u_por_costear}, "
            f"Costeadas: {u_costeadas}"
        )
        return info

    # Paso 2: Produccion equivalente (promedio ponderado)
    info.prod_equivalente_md = info.u_terminadas + info.u_finales * (info.p_avance_final_md / 100.0)
    info.prod_equivalente_conv = info.u_terminadas + info.u_finales * (info.p_avance_final_conv / 100.0)

    if info.prod_equivalente_md <= 0 or info.prod_equivalente_conv <= 0:
        info.error = "La produccion equivalente debe ser mayor a 0."
        return info

    # Paso 3: Costos unitarios
    costo_total_md = info.costo_inicial_md + info.costo_md_periodo
    costo_total_conv = info.costo_inicial_conv + info.costo_mod_periodo + info.costo_cif_periodo

    info.costo_unitario_md = costo_total_md / info.prod_equivalente_md
    info.costo_unitario_conv = costo_total_conv / info.prod_equivalente_conv
    info.costo_unitario_total = info.costo_unitario_md + info.costo_unitario_conv

    # Distribucion
    info.costo_terminadas = info.u_terminadas * info.costo_unitario_total

    costo_finales_md = (
        info.u_finales * (info.p_avance_final_md / 100.0) * info.costo_unitario_md
    )
    costo_finales_conv = (
        info.u_finales * (info.p_avance_final_conv / 100.0) * info.costo_unitario_conv
    )
    info.costo_finales = costo_finales_md + costo_finales_conv
    info.costo_total = info.costo_terminadas + info.costo_finales

    return info
