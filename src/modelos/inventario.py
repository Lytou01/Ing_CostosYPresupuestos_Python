from dataclasses import dataclass, field


@dataclass
class Lote:
    id: int
    cantidad: float
    costo_unitario: float
    fecha: str = ""

    @property
    def costo_total(self) -> float:
        return self.cantidad * self.costo_unitario


@dataclass
class MovimientoKardex:
    tipo: str
    id_lote: int
    cantidad: float
    costo_unitario: float
    costo_total: float
    saldo_cantidad: float
    saldo_costo: float
    fecha: str = ""


@dataclass
class ResultadoRequisicion:
    costo_total: float = 0.0
    detalle: list[dict] = field(default_factory=list)
    error: str = ""
