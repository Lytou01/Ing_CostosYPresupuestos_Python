from src.modelos.abc import Caso
from src.modelos.inventario import Lote, MovimientoKardex
from src.modelos.orden_trabajo import OrdenDeTrabajo
from src.modelos.proceso import InformeProduccion

# --- ABC ---
caso_abc: Caso = Caso()

# --- Inventario ---
mp_lotes: list[Lote] = []
kardex_mp: list[MovimientoKardex] = []
mp_id_counter: int = 0

# --- Ordenes de trabajo ---
ordenes: list[OrdenDeTrabajo] = []
orden_id_counter: int = 0

# --- Procesos ---
ultimo_informe: InformeProduccion | None = None
