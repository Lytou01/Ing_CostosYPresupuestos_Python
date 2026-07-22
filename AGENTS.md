# AGENTS.md — Sistema de Costeo (Flask)

## Run

```bash
pip install -r requirements.txt
python app.py
```

Dependencias: `flask>=3.0.0`, `pytest` (dev).

## Testing

```bash
pip install pytest
pytest tests/ -v
```

Los tests cubren 3 fases:

| Fase | Descripción | Tests |
|------|------------|-------|
| **FASE 1** | Validaciones estrictas (no-negatividad, % range, flujo físico, división por cero) | 25 |
| **FASE 2** | Exactitud de cálculos (Órdenes, Procesos, ABC) | 11 |
| **FASE 3** | No-regresión tras correcciones | 2 |

Archivo: `tests/test_costos_especificos.py` — usa Flask test client + asserts directos.

## Architecture

```
sistema_costeo/
├── app.py                         # Flask: rutas, f_soles filter, flash messages
├── tests/
│   └── test_costos_especificos.py # 38 tests, 3 fases
├── src/
│   ├── estado.py                  # Estado global en memoria
│   ├── datos/
│   │   └── caso_joaa.py           # Datos JOAA de ejemplo
│   ├── modelos/
│   │   ├── abc.py                 # Producto, PartidaCIF, Caso
│   │   ├── inventario.py          # Lote, MovimientoKardex
│   │   ├── orden_trabajo.py       # OrdenDeTrabajo
│   │   └── proceso.py             # InformeProduccion
│   └── calculos/
│       ├── abc.py                 # calcular_todo, calcular_costeo_abc
│       ├── inventario.py          # PEPS (ingresar_lote, requisicion)
│       ├── ordenes.py             # calcular_costo_orden
│       └── procesos.py            # calcular_informe (promedio ponderado)
└── templates/                     # Jinja2 + Tailwind CSS v3 CDN
```

Relative imports: `from ..modelos.abc import ...`.

## Validaciones implementadas

| Regla | Módulo | Ubicación |
|-------|--------|-----------|
| No-negatividad (campos monetarios, horas, tasas, unidades) | Todas las rutas POST | `app.py` — validación antes de crear modelos |
| Porcentajes 0-100% (avance final MD y conversión) | Procesos | `app.py:procesos_informe()` |
| Ecuación de flujo físico: (U. iniciales + U. comenzadas) == (U. terminadas + U. finales) | Procesos | `src/calculos/procesos.py:9-14` |
| División por cero: VAE > 0, base tradicional > 0, prod. equivalente > 0 | ABC + Procesos | `src/modelos/abc.py`, `src/calculos/procesos.py` |
| Validación de modelo (`.validar()`) | ABC | `app.py` rutas productos y actividades |

## Domain terminology

| Term | Meaning |
|---|---|
| **CIF** | Costos Indirectos de Fabricacion |
| **CIFA** | CIF Aplicados (portion of CIF assigned to a product) |
| **Partida CIF** | Activity line item (preparacion, manejo, etc.) |
| **Impulsador de costos** | Cost driver |
| **Tasa tradicional** | `CIF total / base de asignacion` |
| **VAE** | Valor Anual Estimado del impulsador |

All values in **S/. (soles peruanos)**. UI in **Spanish**.

## Formulas

**Tradicional:** `tasa = CIF_total / base` → `CIFA = MOD * tasa` → `costo_total = MD + MOD + CIFA`

**ABC:** `costo_por_unidad = costo_anual / VAE` → `CIFA_parcial = consumo * costo_por_unidad` → `CIFA_ABC = sum(CIFA_parciales)`

**Procesos (promedio ponderado):** `PE = u_term + u_final * (%avance/100)` → `costo_unit = (costo_inicial + costo_periodo) / PE` → distrubución por PE

**Órdenes:** `CIF_aplicado = tasa_cif * base_cif_real` → `costo_total = CMD + MOD + CIF_aplicado`
