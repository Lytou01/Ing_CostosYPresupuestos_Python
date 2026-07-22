# Rol
Actúa como un **Desarrollador Senior de Software y Experto en Contabilidad de Costos**.

# Objetivo
Desarrollar una **aplicación web Flask** que calcule el costo de productos utilizando tres sistemas:
1. **Costeo por Órdenes de Trabajo**
2. **Costeo por Procesos**
3. **Costeo ABC (Activity Based Costing)**

Todos los módulos se alimentan de un **Sistema de Inventario central** con valuación **PEPS**.

# Stack técnico

| Componente | Elección |
|---|---|
| Backend | **Flask** (Python) |
| Frontend | **Tailwind CSS v3 (CDN)** + Jinja2 templates |
| Diseño | Sidebar + contenido, formulario izquierda / tabla derecha |
| Persistencia | **En memoria**: diccionarios y listas globales en `src/estado.py` |
| Moneda | Soles peruanos (S/.) |
| Idioma | Español (toda la UI) |

# Paleta de colores — Tailwind config

```html
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          navy:      { '900': '#0B1F3B' },
          copper:    { '500': '#B87333' },
          leaf:      { '500': '#1F6F54' },
          surface:   '#F2F5F8',
          'txt-sec': '#4B5563',
        }
      }
    }
  }
</script>
```

| Token CSS | Hex | Uso |
|---|---|---|
| `navy-900` | `#0B1F3B` | Sidebar, headers, totales clave |
| `txt-sec` | `#4B5563` | Texto secundario, bordes, iconos |
| `surface` | `#F2F5F8` | Fondos de tarjetas, paneles |
| `leaf-500` | `#1F6F54` | Crecimiento, estados confirmados, márgenes positivos |
| `copper-500` | `#B87333` | Costos variables, alertas, gastos |

**Reglas de diseño**:
- Animaciones rápidas (≤200ms), sin excesos.
- Formulario a la izquierda, tabla de resultados a la derecha en cada pantalla.
- Sidebar fijo de 240px con links a: Inventario, Órdenes, Procesos, ABC.
- Tablas con striped rows (`bg-surface` / `bg-white`).

# Estructura de archivos

```
sistema_costeo/
├── app.py                         # Flask: factory, rutas, blueprints
├── requirements.txt               # flask
├── src/
│   ├── __init__.py
│   ├── estado.py                  # Estado global en memoria
│   ├── datos/
│   │   └── caso_joaa.py           # Datos JOAA (existente, a migrar)
│   ├── modelos/
│   │   ├── inventario.py          # Lote, Almacen, MovimientoKardex
│   │   ├── orden_trabajo.py       # OrdenDeTrabajo
│   │   ├── proceso.py             # InformeProduccion
│   │   └── abc.py                 # Producto, PartidaCIF, Caso (migrado)
│   └── calculos/
│       ├── inventario.py          # PEPS
│       ├── ordenes.py             # Costeo por órdenes
│       ├── procesos.py            # Costeo por procesos (promedio ponderado)
│       └── abc.py                 # calcular_todo, calcular_costeo_abc (migrado)
├── templates/
│   ├── base.html                  # Layout común (sidebar + contenido)
│   ├── index.html                 # Dashboard
│   ├── inventario/
│   │   ├── dashboard.html         # Saldos de los 3 almacenes
│   │   ├── materia_prima.html     # Ingreso de lotes + kardex
│   │   └── requisicion.html       # Requisición de materiales (PEPS)
│   ├── ordenes/
│   │   ├── listar.html            # Lista de órdenes
│   │   └── detalle.html           # Hoja de costos de una orden
│   ├── procesos/
│   │   └── informe.html           # Informe de producción
│   └── abc/
│       ├── productos.html         # CRUD productos (paso 1)
│       ├── tradicional.html       # CIF y base tradicional (paso 2)
│       ├── actividades.html       # CRUD partidas CIF (paso 3)
│       ├── consumos.html          # Matriz consumo impulsadores (paso 4)
│       └── resultados.html        # Comparación Tradicional vs ABC (paso 5)
```

# Estado global (src/estado.py)

```python
# Inventarios
mp_lotes: list[Lote] = []          # Materia prima
pp_lotes: list[Lote] = []          # Productos en proceso
pt_lotes: list[Lote] = []          # Productos terminados
kardex_mp: list[MovimientoKardex] = []

# Órdenes de trabajo
ordenes: list[OrdenDeTrabajo] = []

# Costeo por procesos
informe_actual: InformeProduccion | None = None

# ABC
caso_abc: Caso = Caso()
```

---

# FASE 0 — Esqueleto Flask + Tailwind + Sidebar

## Objetivo
Dejar la app corriendo con navegación funcional entre módulos vacíos. Tailwind cargado vía CDN. Sidebar renderizado con `base.html`.

## Archivos a crear

### `app.py`
```python
from flask import Flask, render_template, redirect, url_for

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/inventario")
def inventario_dashboard():
    return render_template("inventario/dashboard.html")

@app.route("/ordenes")
def ordenes_listar():
    return render_template("ordenes/listar.html")

@app.route("/procesos")
def procesos_informe():
    return render_template("procesos/informe.html")

@app.route("/abc")
def abc_productos():
    return render_template("abc/productos.html")

if __name__ == "__main__":
    app.run(debug=True)
```

### `templates/base.html`
Estructura:
- Sidebar fijo izquierdo (`w-60 bg-navy-900 text-white h-screen fixed`)
- Íconos o labels: Inventario, Órdenes, Procesos, ABC
- Zona de contenido derecho (`ml-60 p-6 min-h-screen bg-surface`)
- Link activo resaltado con `bg-white/10`
- Tailwind CDN: `<script src="https://cdn.tailwindcss.com"></script>` + config de colores

### `requirements.txt`
```
flask>=3.0.0
```

### Templates placeholder
Cada template extiende `base.html` y tiene un `<h1>` con el nombre del módulo.

## Verificación
- `flask run` → arranca sin errores
- Navegar entre los 5 tabs del sidebar → cada uno muestra su placeholder
- Sidebar con link activo resaltado según ruta actual
- Paleta de colores visible en sidebar y fondo

---

# FASE 1 — Módulo de Inventarios (Kardex PEPS)

## Modelos: `src/modelos/inventario.py`

```python
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Lote:
    id: int
    cantidad: float
    costo_unitario: float
    fecha: str = ""          # "YYYY-MM-DD"

    @property
    def costo_total(self) -> float:
        return self.cantidad * self.costo_unitario

    @property
    def cantidad_disponible(self) -> float:
        return self._disponible

@dataclass
class MovimientoKardex:
    tipo: str                 # "ENTRADA" | "SALIDA"
    id_lote: int
    cantidad: float
    costo_unitario: float
    costo_total: float
    saldo_cantidad: float
    saldo_costo: float
    fecha: str = ""

@dataclass
class ResultadoRequisicion:
    costo_total: float
    detalle: list[dict]       # [{id_lote, cantidad_tomada, costo_unitario, subtotal}]
    error: str = ""
```

## Cálculos: `src/calculos/inventario.py`

### `ingresar_lote(cantidad, costo_unitario, fecha="") -> Lote`
- Crea un `Lote` con ID autoincremental.
- Agrega a `estado.mp_lotes`.
- Registra `MovimientoKardex` de tipo "ENTRADA".
- Devuelve el lote creado.

### `requisicion_materiales(cantidad_solicitada) -> ResultadoRequisicion`
- Ordena `estado.mp_lotes` por `fecha` ascendente (PEPS).
- Recorre lotes del más antiguo al más nuevo.
- Descuenta de cada lote hasta cubrir la cantidad solicitada.
- Si no hay suficiente inventario → `error="Stock insuficiente"`.
- Registra `MovimientoKardex` por cada lote afectado (tipo "SALIDA").
- Elimina o marca lotes cuyo saldo queda en 0.
- Devuelve `ResultadoRequisicion` con costo total y detalle.

### `obtener_saldo_mp() -> float`
- Suma `lote.cantidad` de todos los lotes en `estado.mp_lotes`.

## Rutas

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/inventario` | Dashboard: saldos MP, PP, PT + tabla kardex |
| `POST` | `/inventario/materia-prima/ingresar` | Form: cantidad, costo_unitario → crea lote |
| `POST` | `/inventario/requisicion` | Form: cantidad → ejecuta PEPS, muestra detalle |

## Template: `templates/inventario/dashboard.html`
- Layout: izquierda (formularios), derecha (tabla kardex).
- Sección Materia Prima: formulario de ingreso (2 campos + botón).
- Sección Requisición: formulario (1 campo cantidad + botón).
- Resultado de requisición: tabla con detalle (lote, cantidad tomada, costo unitario, subtotal) + costo total.
- Tabla Kardex: columnas = [Fecha, Tipo, Lote, Cantidad, Costo Unitario, Costo Total, Saldo Cantidad, Saldo Costo].

## Verificación
```
# Test 1: Ingresar dos lotes
POST /inventario/materia-prima/ingresar  →  cantidad=100, costo_unitario=5
POST /inventario/materia-prima/ingresar  →  cantidad=50,  costo_unitario=8

# Test 2: Requisición 80u → debe tomar 80u del lote 1 (S/400)
POST /inventario/requisicion  →  cantidad=80
Resultado esperado: costo_total=400, detalle=[{lote1, 80, 5, 400}]

# Test 3: Requisición 50u → 20u restantes lote1 (S/100) + 30u lote2 (S/240) = S/340
POST /inventario/requisicion  →  cantidad=50
Resultado esperado: costo_total=340, detalle=[{lote1,20,5,100},{lote2,30,8,240}]

# Test 4: Stock insuficiente
POST /inventario/requisicion  →  cantidad=999
Resultado esperado: error="Stock insuficiente. Disponible: 20.0"
```

---

# FASE 2 — Costeo por Órdenes de Trabajo

## Modelos: `src/modelos/orden_trabajo.py`

```python
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class OrdenDeTrabajo:
    id: int
    numero_orden: str          # ej. "OT-001"
    cliente: str
    descripcion: str           # producto/servicio
    cantidad_unidades: int
    fecha: str = ""

    # Acumulación de costos
    cmd: float = 0.0           # Materiales directos (del inventario)
    horas_mod: float = 0.0     # Horas totales de mano de obra
    tarifa_hora: float = 0.0   # S/. por hora
    tasa_cif: float = 0.0      # Tasa predeterminada CIF
    base_cif_real: float = 0.0 # Base real (ej. HMOD)

    # Costos calculados
    mod: float = 0.0           # = horas_mod * tarifa_hora
    cif_aplicado: float = 0.0  # = tasa_cif * base_cif_real
    costo_total: float = 0.0   # = cmd + mod + cif_aplicado
    costo_unitario: float = 0.0 # = costo_total / cantidad_unidades

    estado: str = "abierta"    # "abierta" | "cerrada"
```

## Cálculos: `src/calculos/ordenes.py`

### `calcular_costo_orden(orden: OrdenDeTrabajo) -> OrdenDeTrabajo`
- `orden.mod = orden.horas_mod * orden.tarifa_hora`
- `orden.cif_aplicado = orden.tasa_cif * orden.base_cif_real`
- `orden.costo_total = orden.cmd + orden.mod + orden.cif_aplicado`
- Si `orden.cantidad_unidades > 0`: `orden.costo_unitario = orden.costo_total / orden.cantidad_unidades`

### `asignar_materiales(orden: OrdenDeTrabajo, resultado_requisicion) -> OrdenDeTrabajo`
- `orden.cmd = resultado_requisicion.costo_total`
- Recalcula `calcular_costo_orden(orden)`

## Rutas

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/ordenes` | Lista de órdenes + botón "Nueva orden" |
| `GET` | `/ordenes/nueva` | Formulario de creación |
| `POST` | `/ordenes/nueva` | Crea orden y redirige a su detalle |
| `GET` | `/ordenes/<id>` | Hoja de costos detallada |
| `POST` | `/ordenes/<id>/materiales` | Requisita materiales del inventario y asigna CMD |
| `POST` | `/ordenes/<id>/cerrar` | Cambia estado a "cerrada" |

## Templates

### `templates/ordenes/listar.html`
- Tabla: [N° Orden, Cliente, Descripción, Cantidad, Costo Total, Costo Unitario, Estado]
- Botón "Nueva orden" → `/ordenes/nueva`
- Click en fila → `/ordenes/<id>`

### `templates/ordenes/nueva.html`
- Formulario (izquierda): número, cliente, descripción, cantidad, horas MOD, tarifa/hora, tasa CIF, base real CIF
- Al guardar: POST → crea orden → redirect a detalle

### `templates/ordenes/detalle.html`
- Hoja de costos con diseño tipo ficha.
- Secciones:
  1. Datos generales (número, cliente, fecha, estado)
  2. Materiales Directos (CMD): botón "Requisitar del inventario" → modal o form inline con cantidad
  3. Mano de Obra Directa (MOD): muestra horas × tarifa = resultado
  4. CIF Aplicado: muestra tasa × base real = resultado
  5. Totales: costo total, costo unitario

## Verificación
```
# Habiendo ingresado lotes en Fase 1:
# 1. Crear orden
POST /ordenes/nueva → numero="OT-001", cliente="Mueblería SA",
     cantidad=100, horas_mod=200, tarifa_hora=25,
     tasa_cif=10, base_cif_real=6000

# 2. Requisitar materiales (CMD)
POST /ordenes/1/materiales → cantidad=80
# CMD = 400 (tomado del inventario PEPS)

# 3. Verificar hoja de costos
GET /ordenes/1
MOD = 200 * 25 = 5000
CIF = 10 * 6000 = 60000
Costo total = 400 + 5000 + 60000 = 65400
Costo unitario = 65400 / 100 = 654.00
```

---

# FASE 3 — Costeo por Procesos

## Modelos: `src/modelos/proceso.py`

```python
from dataclasses import dataclass

@dataclass
class InformeProduccion:
    departamento: str
    periodo: str

    # Flujo físico
    u_iniciales: int = 0
    p_avance_inicial_md: float = 0.0      # % avance inicial MD
    p_avance_inicial_conv: float = 0.0    # % avance inicial conversión
    costo_inicial_md: float = 0.0
    costo_inicial_conv: float = 0.0

    u_comenzadas: int = 0
    u_terminadas: int = 0
    u_finales: int = 0
    p_avance_final_md: float = 0.0        # % avance final MD
    p_avance_final_conv: float = 0.0      # % avance final conversión

    # Costos del período
    costo_md_periodo: float = 0.0
    costo_mod_periodo: float = 0.0
    costo_cif_periodo: float = 0.0

    # Resultados calculados
    prod_equivalente_md: float = 0.0
    prod_equivalente_conv: float = 0.0
    costo_unitario_md: float = 0.0
    costo_unitario_conv: float = 0.0
    costo_unitario_total: float = 0.0
    costo_terminadas: float = 0.0
    costo_finales: float = 0.0
    costo_total: float = 0.0
    error: str = ""
```

## Cálculos: `src/calculos/procesos.py`

### `calcular_informe(informe: InformeProduccion) -> InformeProduccion`

**Paso 1 — Flujo físico**
```
u_por_costear = u_iniciales + u_comenzadas
u_costeadas = u_terminadas + u_finales
# Validar: u_por_costear == u_costeadas
```

**Paso 2 — Producción equivalente (promedio ponderado)**
```
# Materiales Directos
prod_equivalente_md = u_terminadas + (u_finales * p_avance_final_md / 100)

# Costos de Conversión (MOD + CIF)
prod_equivalente_conv = u_terminadas + (u_finales * p_avance_final_conv / 100)
```

**Paso 3 — Costos unitarios**
```
costo_total_md = costo_inicial_md + costo_md_periodo
costo_total_conv = costo_inicial_conv + costo_mod_periodo + costo_cif_periodo

costo_unitario_md = costo_total_md / prod_equivalente_md
costo_unitario_conv = costo_total_conv / prod_equivalente_conv
costo_unitario_total = costo_unitario_md + costo_unitario_conv

# Distribución
costo_terminadas = u_terminadas * costo_unitario_total
costo_finales_md = (u_finales * p_avance_final_md / 100) * costo_unitario_md
costo_finales_conv = (u_finales * p_avance_final_conv / 100) * costo_unitario_conv
costo_finales = costo_finales_md + costo_finales_conv
```

## Rutas

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/procesos` | Formulario del informe |
| `POST` | `/procesos` | Recibe inputs, calcula y muestra resultados |

## Template: `templates/procesos/informe.html`

**Panel izquierdo — Formulario (dividido en pasos visuales):**
- **Paso 1: Flujo Físico**
  - U. iniciales en proceso, % avance inicial MD, % avance inicial conv
  - Costo inicial MD, Costo inicial conversión
  - U. comenzadas, U. terminadas, U. finales en proceso
- **Paso 2: Grado de avance final**
  - % avance final MD
  - % avance final conversión
- **Paso 3: Costos del período**
  - Costo MD del período
  - Costo MOD del período
  - Costo CIF del período

**Panel derecho — Resultados (tablas):**
1. Flujo físico (validación de cuadre)
2. Producción equivalente (MD, Conversión)
3. Costos unitarios (MD, Conversión, Total)
4. Distribución (Terminadas, Finales)

## Verificación
```
Datos de entrada:
  u_iniciales=500, p_avance_inicial_md=60, p_avance_inicial_conv=40
  costo_inicial_md=15000, costo_inicial_conv=8000
  u_comenzadas=2000, u_terminadas=2100, u_finales=400
  p_avance_final_md=100, p_avance_final_conv=50
  costo_md_periodo=50000, costo_mod_periodo=30000, costo_cif_periodo=20000

Resultados esperados:
  Flujo: 500+2000=2500, 2100+400=2500 ✓
  Prod eq MD: 2100 + 400*1.00 = 2500
  Prod eq conv: 2100 + 400*0.50 = 2300
  Costo total MD: 15000+50000=65000 → unit MD=65000/2500=26.00
  Costo total conv: 8000+30000+20000=58000 → unit conv=58000/2300≈25.22
  Costo unit total ≈ 51.22
  Costo terminadas: 2100*51.22 ≈ 107,562
  Costo finales: 400*1.0*26.00 + 400*0.5*25.22 = 10400+5044 ≈ 15,444
```

---

# FASE 4 — Costeo ABC (Migración del código existente)

## Archivos a reutilizar (sin cambios de lógica)

### `src/modelos/abc.py`
Copiar desde `src/modelos/modelos.py` existente:
- `Producto` (con campos tradicional + abc)
- `PartidaCIF` (con calcular_costo_por_unidad)
- `Caso` (con calcular_tasa_tradicional, validar)

### `src/calculos/abc.py`
Copiar desde `src/calculos/calculos.py` existente:
- `calcular_costeo_tradicional(caso)`
- `calcular_costeo_abc(caso)`
- `calcular_todo(caso) -> list[str]`

### `src/datos/caso_joaa.py`
Copiar tal cual. Ajustar imports a `from ..modelos.abc import Caso, Producto, PartidaCIF`.

## Rutas (páginas separadas)

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/abc/productos` | CRUD productos |
| `POST` | `/abc/productos` | Guarda lista de productos en `caso_abc` |
| `GET` | `/abc/tradicional` | Formulario CIF total y base tradicional |
| `POST` | `/abc/tradicional` | Guarda en `caso_abc` |
| `GET` | `/abc/actividades` | CRUD partidas CIF |
| `POST` | `/abc/actividades` | Guarda en `caso_abc` |
| `GET` | `/abc/consumos` | Matriz producto × impulsador |
| `POST` | `/abc/consumos` | Guarda consumos en `caso_abc` |
| `GET` | `/abc/resultados` | Muestra las 4 tablas (Tradicional, ABC, Comparación, Actividades) |
| `POST` | `/abc/cargar-joaa` | Carga `crear_caso_joaa()` en `caso_abc`, redirige a resultados |

## Templates

### `templates/abc/productos.html`
- Formulario dinámico: añadir/quitar filas de producto con campos: nombre, MO directa, materiales directos, unidades producidas, precio venta unitario
- Botón "Siguiente" → guarda y redirige a `/abc/tradicional`

### `templates/abc/tradicional.html`
- Formulario: CIF estimado total (S/.), base de asignación tradicional (S/.), origen de la base
- Muestra tasa calculada en tiempo real (si hay valores)
- Botón "Siguiente" → `/abc/actividades`

### `templates/abc/actividades.html`
- Tabla editable: [Actividad, Costo anual, Impulsador, Valor anual estimado, Costo x unidad (auto)]
- Botón "+ Agregar actividad"
- Botón "Siguiente" → `/abc/consumos`

### `templates/abc/consumos.html`
- Matriz: filas = impulsadores, columnas = productos
- Cada celda: input para cantidad consumida del impulsador por ese producto
- Botón "Calcular y ver resultados" → POST, calcula, redirige a `/abc/resultados`

### `templates/abc/resultados.html`
- Botón "Cargar caso JOAA" (si no hay datos cargados aún)
- 4 tabs (usando JS/Tailwind): Tradicional, ABC, Comparación, Actividades
- Tabla Tradicional: concepto × productos, incluye tasa, CIFA, costo total, costo unitario, margen
- Tabla ABC: igual pero con desglose por partida CIF
- Tabla Comparación: CIFA, Costo total, Costo unitario, Margen (tradicional vs ABC vs diferencia)
- Tabla Actividades: resumen de partidas CIF con consumos y CIFA parcial por producto

## Verificación
```
POST /abc/cargar-joaa
→ Redirige a /abc/resultados

Verificar datos cargados:
  Productos: Pala modelo 350, Podadora modelo 600
  Partidas: 4 actividades (preparacion, manejo, depreciacion, otros)
  Consumos: matriz 2×4 con valores del caso JOAA

Resultado esperado (debe coincidir con código existente):
  Pala 350:
    CIFA trad: 459,000.00    Costo unit trad: 8.28    Margen trad: 0.72
    CIFA ABC:  39,000.00     Costo unit ABC:  3.34    Margen ABC:  5.66

  Podadora 600:
    CIFA trad: 60,000.00     Costo unit trad: 150.00   Margen trad: 150.00
    CIFA ABC:  240,000.00    Costo unit ABC:  375.00   Margen ABC:  -75.00
```

---

# FASE 5 — Dashboard y refinamientos

## Dashboard (`/`)
- Tarjetas resumen:
  - Saldo Materia Prima (S/.)
  - Saldo Productos en Proceso (S/.)
  - Saldo Productos Terminados (S/.)
  - Órdenes abiertas (cantidad)
  - Última orden creada
- Links rápidos a cada módulo (tarjetas clickeables)
- Diseño limpio con grid de 3 columnas (Tailwind `grid grid-cols-3 gap-4`)

## Refinamientos
- Validación de formularios del lado servidor con mensajes flash
- Feedback visual en campos inválidos (borde `border-copper-500`)
- Formato monetario consistente: `S/. X,XXX.XX` en todas las tablas
- Exportar resultados ABC a CSV (heredado de `persistencia.py`)
- Breadcrumb en cada pantalla para navegación contextual

---

# Reglas de implementación

1. **Implementar fase por fase, en orden secuencial.** No avanzar a la siguiente sin verificar la actual.
2. **Probar cada fase** con los datos de verificación indicados antes de continuar.
3. **Reutilizar modelos y cálculos existentes** del proyecto tkinter (ABC). Solo cambiar imports.
4. **No usar animaciones complejas.** Transiciones CSS rápidas (≤200ms).
5. **No usar JavaScript frameworks.** Solo vanilla JS para interactividad mínima (tabs, formularios dinámicos).
6. **Estado en memoria.** `src/estado.py` contiene todas las variables globales. Sin base de datos.
7. **Formato de moneda:** Helper `f_soles(valor) -> str` que devuelve `"S/. X,XXX.XX"`.
8. **UI en español.** Todos los labels, mensajes, y textos en español.
