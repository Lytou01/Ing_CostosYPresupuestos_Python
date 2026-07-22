# AGENTS.md - Sistema de Costeo ABC

## Run

```bash
pip install -r requirements.txt
python main.py
```

Single dependency: `customtkinter>=6.0.0`. No build step, no test runner, no linter/formatter config.

## Architecture

Flat package layout under `src/`. Each subpackage has exactly one module:
- `src/modelos/modelos.py` — domain classes: `Producto`, `PartidaCIF`, `Caso`
- `src/calculos/calculos.py` — `calcular_todo(caso)`, `calcular_costeo_tradicional(caso)`, `calcular_costeo_abc(caso)`
- `src/ui/app.py` — single `App(ctk.CTk)` class, 6-step wizard (index 0-5)
- `src/datos/caso_joaa.py` — `crear_caso_joaa()` factory; **this is the source of truth for JOAA data**
- `src/persistencia/persistencia.py` — `guardar_caso()`, `cargar_caso()` via JSON

`main.py` → `src.ui.app.iniciar_app()`.

Relative imports use `from ..modelos.modelos import ...` pattern.

## Domain terminology

| Term | Meaning |
|---|---|
| **CIF** | Costos Indirectos de Fabricacion — total indirect costs |
| **CIFA** | CIF Aplicados — the portion of CIF assigned to a product (always use "CIFA" in UI, never "CIF aplicado") |
| **Partida CIF** | A line item breaking down CIF into activities (e.g., preparation, material handling) |
| **Impulsador de costos** | Cost driver — the variable that distributes a CIF item across products |
| **Tasa tradicional** | Single rate: `CIF total / base de asignacion`, the traditional costing factor |

All monetary values in **soles peruanos (S/.)**. All UI text in **Spanish**.

## Formulas (as implemented in code)

**Tradicional:**
```
tasa = CIF_estimado_total / base_asignacion_tradicional
CIFA_producto = mano_obra_directa * tasa
costo_total = materiales_directos + mano_obra_directa + CIFA
costo_unitario = costo_total / unidades_producidas
margen = precio_venta_unitario - costo_unitario
```

**ABC:**
```
costo_por_unidad = costo_anual_partida / valor_anual_estimado_impulsador
CIFA_parcial = consumo_impulsador * costo_por_unidad
CIFA_ABC = sum(CIFA_parciales)
costo_total = materiales_directos + mano_obra_directa + CIFA_ABC
costo_unitario = costo_total / unidades_producidas
margen = precio_venta_unitario - costo_unitario
```

## Important: JOAA data mismatch

The example data in this file's older revision (sections 3.x) does **not** match the code in `src/datos/caso_joaa.py`. The code is the source of truth. Key differences:
- MO Pala: code uses 91,800 (not 3,000,000), Podadora: 12,000 (not 8,000,000)
- Materials: Pala 153,000, Podadora 48,000
- Units: Pala 85,000, Podadora 800

If you need JOAA numbers, read `src/datos/caso_joaa.py` directly.

## UI notes

- 6-step wizard: Inicio(0) → Productos(1) → CIF Tradicional(2) → Actividades(3) → Consumos(4) → Resultados(5)
- Orange professional palette defined as `CLR_*` constants in `app.py`
- All monetary formatting via `f_soles(valor: float) -> str` returning `"S/. X,XXX.XX"`
- Sensitivity analysis sliders on step 5 recalculate everything in real-time
- Results tab has 4 sub-tabs: Tradicional, ABC, Comparacion, Actividades
