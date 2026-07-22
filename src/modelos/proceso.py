from dataclasses import dataclass


@dataclass
class InformeProduccion:
    departamento: str
    periodo: str

    u_iniciales: int = 0
    p_avance_inicial_md: float = 0.0
    p_avance_inicial_conv: float = 0.0
    costo_inicial_md: float = 0.0
    costo_inicial_conv: float = 0.0

    u_comenzadas: int = 0
    u_terminadas: int = 0
    u_finales: int = 0
    p_avance_final_md: float = 0.0
    p_avance_final_conv: float = 0.0

    costo_md_periodo: float = 0.0
    costo_mod_periodo: float = 0.0
    costo_cif_periodo: float = 0.0

    prod_equivalente_md: float = 0.0
    prod_equivalente_conv: float = 0.0
    costo_unitario_md: float = 0.0
    costo_unitario_conv: float = 0.0
    costo_unitario_total: float = 0.0
    costo_terminadas: float = 0.0
    costo_finales: float = 0.0
    costo_total: float = 0.0
    error: str = ""


@dataclass
class TabFlujoFisico:
    u_por_costear: int = 0
    u_costeadas: int = 0
    cuadra: bool = True


@dataclass
class TabProdEquivalente:
    md: float = 0.0
    conversion: float = 0.0


@dataclass
class TabCostosUnitarios:
    total_md: float = 0.0
    total_conv: float = 0.0
    unitario_md: float = 0.0
    unitario_conv: float = 0.0
    unitario_total: float = 0.0
