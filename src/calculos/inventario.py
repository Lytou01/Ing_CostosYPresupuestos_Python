from datetime import date

from ..estado import mp_lotes, kardex_mp, mp_id_counter
from ..modelos.inventario import Lote, MovimientoKardex, ResultadoRequisicion


def _saldo_mp() -> float:
    return sum(l.cantidad for l in mp_lotes)


def _saldo_costo_mp() -> float:
    return sum(l.costo_total for l in mp_lotes)


def _proximo_id() -> int:
    global mp_id_counter
    mp_id_counter += 1
    return mp_id_counter


def ingresar_lote(cantidad: float, costo_unitario: float, fecha: str = "") -> Lote:
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor a 0")
    if costo_unitario < 0:
        raise ValueError("El costo unitario no puede ser negativo")

    f = fecha or date.today().isoformat()
    saldo_ant = _saldo_mp()
    costo_ant = _saldo_costo_mp()

    lote = Lote(id=_proximo_id(), cantidad=cantidad, costo_unitario=costo_unitario, fecha=f)
    mp_lotes.append(lote)

    saldo_nuevo = saldo_ant + cantidad
    costo_nuevo = costo_ant + lote.costo_total
    kardex_mp.append(MovimientoKardex(
        tipo="ENTRADA", id_lote=lote.id,
        cantidad=cantidad, costo_unitario=costo_unitario,
        costo_total=lote.costo_total,
        saldo_cantidad=saldo_nuevo,
        saldo_costo=costo_nuevo,
        fecha=f,
    ))

    return lote


def requisicion_materiales(cantidad_solicitada: float) -> ResultadoRequisicion:
    if cantidad_solicitada <= 0:
        return ResultadoRequisicion(error="La cantidad solicitada debe ser mayor a 0")

    disponible = _saldo_mp()
    if cantidad_solicitada > disponible:
        return ResultadoRequisicion(
            error=f"Stock insuficiente. Disponible: {disponible:,.2f}, Solicitado: {cantidad_solicitada:,.2f}"
        )

    # Ordenar lotes por fecha ascendente (PEPS)
    lotes_ordenados = sorted(mp_lotes, key=lambda l: l.fecha)
    restante = cantidad_solicitada
    detalle = []
    costo_total = 0.0
    afectados: list[Lote] = []

    for lote in lotes_ordenados:
        if restante <= 0:
            break
        if lote.cantidad <= restante:
            tomado = lote.cantidad
            subtotal = tomado * lote.costo_unitario
            detalle.append({"id_lote": lote.id, "cantidad": tomado, "costo_unitario": lote.costo_unitario, "subtotal": subtotal})
            costo_total += subtotal
            restante -= tomado
            lote.cantidad = 0.0
            afectados.append(lote)
        else:
            tomado = restante
            subtotal = tomado * lote.costo_unitario
            detalle.append({"id_lote": lote.id, "cantidad": tomado, "costo_unitario": lote.costo_unitario, "subtotal": subtotal})
            costo_total += subtotal
            lote.cantidad -= tomado
            restante = 0.0

    # Eliminar lotes vacios
    for l in afectados:
        if l.cantidad <= 0:
            mp_lotes.remove(l)

    # Registrar movimiento kardex
    hoy = date.today().isoformat()
    saldo_act = _saldo_mp()
    costo_act = _saldo_costo_mp()
    kardex_mp.append(MovimientoKardex(
        tipo="SALIDA", id_lote=detalle[0]["id_lote"] if detalle else 0,
        cantidad=cantidad_solicitada,
        costo_unitario=costo_total / cantidad_solicitada if cantidad_solicitada > 0 else 0,
        costo_total=costo_total,
        saldo_cantidad=saldo_act,
        saldo_costo=costo_act,
        fecha=hoy,
    ))

    return ResultadoRequisicion(costo_total=costo_total, detalle=detalle)
