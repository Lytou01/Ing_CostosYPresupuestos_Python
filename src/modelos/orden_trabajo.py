from dataclasses import dataclass


@dataclass
class OrdenDeTrabajo:
    id: int
    numero_orden: str
    cliente: str
    descripcion: str
    cantidad_unidades: int
    fecha: str = ""

    cmd: float = 0.0
    horas_mod: float = 0.0
    tarifa_hora: float = 0.0
    tasa_cif: float = 0.0
    base_cif_real: float = 0.0

    mod: float = 0.0
    cif_aplicado: float = 0.0
    costo_total: float = 0.0
    costo_unitario: float = 0.0

    estado: str = "abierta"
