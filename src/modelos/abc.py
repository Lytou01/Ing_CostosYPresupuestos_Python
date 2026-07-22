from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Producto:
    nombre: str
    mano_obra_directa: float = 0.0
    materiales_directos: float = 0.0
    unidades_producidas: int = 0
    precio_venta_unitario: float = 0.0

    costo_total_tradicional: float = 0.0
    costo_unitario_tradicional: float = 0.0
    margen_rentabilidad_tradicional: float = 0.0
    cifa_tradicional: float = 0.0

    costo_total_abc: float = 0.0
    costo_unitario_abc: float = 0.0
    margen_rentabilidad_abc: float = 0.0
    cifa_abc: float = 0.0

    def validar(self) -> list[str]:
        errores = []
        if not self.nombre.strip():
            errores.append("El nombre del producto no puede estar vacio")
        if self.mano_obra_directa < 0:
            errores.append(f"La mano de obra directa de '{self.nombre}' no puede ser negativa")
        if self.materiales_directos < 0:
            errores.append(f"Los materiales directos de '{self.nombre}' no pueden ser negativos")
        if self.unidades_producidas <= 0:
            errores.append(f"Las unidades producidas de '{self.nombre}' deben ser mayores a 0")
        if self.precio_venta_unitario < 0:
            errores.append(f"El precio de venta unitario de '{self.nombre}' no puede ser negativo")
        return errores


@dataclass
class PartidaCIF:
    nombre: str
    costo_anual: float = 0.0
    impulsador: str = ""
    valor_anual_estimado: float = 0.0
    costo_por_unidad_impulsador: float = 0.0

    def calcular_costo_por_unidad(self) -> Optional[str]:
        if self.valor_anual_estimado <= 0:
            return f"El valor anual estimado del impulsador '{self.impulsador}' debe ser mayor a 0"
        self.costo_por_unidad_impulsador = self.costo_anual / self.valor_anual_estimado
        return None

    def validar(self) -> list[str]:
        errores = []
        if not self.nombre.strip():
            errores.append("El nombre de la partida CIF no puede estar vacio")
        if self.costo_anual < 0:
            errores.append(f"El costo anual de '{self.nombre}' no puede ser negativo")
        if not self.impulsador.strip():
            errores.append("El nombre del impulsador de costos no puede estar vacio")
        if self.valor_anual_estimado <= 0:
            errores.append(f"El valor anual estimado de '{self.impulsador}' debe ser mayor a 0")
        return errores


@dataclass
class Caso:
    nombre: str = "Nuevo caso"
    productos: list[Producto] = field(default_factory=list)
    partidas_cif: list[PartidaCIF] = field(default_factory=list)
    cif_estimado_total: float = 0.0
    base_asignacion_tradicional: float = 0.0
    tasa_tradicional: float = 0.0
    origen_base: str = ""
    consumos: dict[str, dict[str, float]] = field(default_factory=dict)

    def calcular_tasa_tradicional(self) -> Optional[str]:
        if self.base_asignacion_tradicional <= 0:
            return "La base de asignacion tradicional debe ser mayor a 0"
        self.tasa_tradicional = self.cif_estimado_total / self.base_asignacion_tradicional
        return None

    def validar(self) -> list[str]:
        errores = []
        if self.cif_estimado_total < 0:
            errores.append("El CIF estimado total no puede ser negativo")
        if self.base_asignacion_tradicional <= 0:
            errores.append("La base de asignacion tradicional debe ser mayor a 0")
        if not self.productos:
            errores.append("Debe definir al menos un producto")
        if not self.partidas_cif:
            errores.append("Debe definir al menos una partida de costos CIF")
        for producto in self.productos:
            errores.extend(producto.validar())
        for partida in self.partidas_cif:
            errores.extend(partida.validar())
        for producto in self.productos:
            if producto.nombre not in self.consumos:
                errores.append(f"Faltan los consumos de impulsadores para '{producto.nombre}'")
                continue
            for partida in self.partidas_cif:
                if partida.impulsador not in self.consumos[producto.nombre]:
                    errores.append(
                        f"Falta el consumo de '{partida.impulsador}' "
                        f"para '{producto.nombre}'"
                    )
        return errores
