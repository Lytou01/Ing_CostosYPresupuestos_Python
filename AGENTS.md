# AGENTS.md - Sistema de Costeo ABC

## 1. Descripcion del proyecto

Aplicacion de escritorio desarrollada en Python con interfaz grafica profesional, sobria y funcional, cuyo proposito es implementar un sistema de costeo basado en actividades (ABC). La herramienta permite comparar el metodo de costeo tradicional (por ordenes de produccion) con el metodo ABC, mostrando de forma clara el costo unitario y el margen de rentabilidad de cada producto bajo ambos enfoques.

Esta dirigida a usuarios sin conocimientos previos en contabilidad de costos: los textos deben ser simples, humanos y directos, guiando unicamente el uso funcional del programa.

La aplicacion incluye un caso de ejemplo integrado (empresa JOAA) y admite el ingreso de datos completamente nuevos para resolver otros escenarios.

---

## 2. Terminologia oficial de la aplicacion

| Termino | Definicion |
|---|---|
| **CIF** | Costos Indirectos de Fabricacion totales, estimados o reales. |
| **CIFA** | Costos Indirectos de Fabricacion Aplicados: el monto de CIF que se asigna a cada producto segun la metodologia de costeo (tradicional o ABC). |
| **Partida de costos CIF** | Cada rubro en que se desglosan los CIF (ej. preparacion, manejo de material, depreciacion, otros). |
| **Impulsador de costos** | Variable que explica y distribuye el consumo de una partida de CIF entre los productos (ej. numero de preparaciones, horas maquina, requisiciones de materiales, puntos de trabajo). |
| **Costo por unidad de impulsador** | Resultado de dividir el costo anual de una partida de CIF entre el valor anual estimado de su impulsador. Es la tasa de asignacion ABC para esa partida. |
| **Tasa tradicional** | Factor unico que relaciona el CIF estimado total con una base de asignacion (usualmente la mano de obra directa). Se expresa como S/. X por cada S/. 1 de mano de obra directa. |
| **Costos directos** | Mano de obra directa y materiales directos, asignados directamente a cada producto sin necesidad de intermediacion. |

### Formato de tabla para partidas CIF

| PARTIDA DE COSTOS CIF | COSTO ANUAL | IMPULSADOR DE COSTOS | VALOR ANUAL ESTIMADO | COSTO POR UNIDAD DE IMPULSADOR |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |

---

## 3. Caso de ejemplo integrado: Empresa JOAA

### 3.1 Productos

| Producto | Descripcion |
|---|---|
| Pala modelo 350 | Pala de uso industrial/rudo |
| Podadora modelo 600 | Podadora de cesped |

### 3.2 Costos directos (por asignar directamente a cada producto)

| Producto | Mano de obra directa | Materiales directos |
|---|---|---|
| Pala 350 | S/. 3,000,000 | S/. 5,000,000 |
| Podadora 600 | S/. 8,000,000 | S/. 12,000,000 |

### 3.3 Costeo tradicional

- **CIF estimado total:** S/. 40,000,000
- **Mano de obra directa estimada total:** S/. 8,000,000
- **Tasa tradicional:** S/. 5.00 por cada S/. 1.00 de mano de obra directa
  - Formula: CIF estimado / MO estimada = 40,000,000 / 8,000,000 = 5.00
- **CIFA por producto:**
  - Pala 350: 3,000,000 x 5.00 = S/. 15,000,000
  - Podadora 600: 8,000,000 x 5.00 = S/. 40,000,000

### 3.4 Costeo ABC - Desglose de partidas CIF

| PARTIDA DE COSTOS CIF | COSTO ANUAL | IMPULSADOR DE COSTOS | VALOR ANUAL ESTIMADO | COSTO POR UNIDAD DE IMPULSADOR |
|---|---|---|---|---|
| Costos de preparacion | S/. 4,000,000 | Numero de preparaciones | 1,000 | S/. 4,000.00 |
| Costos de manejo de material | S/. 2,000,000 | Requisiciones de materiales | 2,000 | S/. 1,000.00 |
| Depreciacion del equipo | S/. 10,000,000 | Horas maquina | 20,000 | S/. 500.00 |
| Otros | S/. 24,000,000 | Puntos de trabajo | 3,000 | S/. 8,000.00 |
| **Total CIF** | **S/. 40,000,000** | | | |

### 3.5 Consumo de impulsadores por producto

| Impulsador de costos | Pala 350 | Podadora 600 | Total |
|---|---|---|---|
| Numero de preparaciones | 2 | 5 | 7 |
| Requisiciones de materiales | 3 | 50 | 53 |
| Horas maquina | 40 | 100 | 140 |
| Puntos de trabajo | 1 | 15 | 16 |

### 3.6 Calculo de CIFA por producto - Metodo ABC

| PARTIDA DE COSTOS CIF | COSTO POR UNIDAD DE IMPULSADOR | CIFA Pala 350 | CIFA Podadora 600 |
|---|---|---|---|
| Costos de preparacion | S/. 4,000.00 | 2 x 4,000 = S/. 8,000 | 5 x 4,000 = S/. 20,000 |
| Costos de manejo de material | S/. 1,000.00 | 3 x 1,000 = S/. 3,000 | 50 x 1,000 = S/. 50,000 |
| Depreciacion del equipo | S/. 500.00 | 40 x 500 = S/. 20,000 | 100 x 500 = S/. 50,000 |
| Otros | S/. 8,000.00 | 1 x 8,000 = S/. 8,000 | 15 x 8,000 = S/. 120,000 |
| **CIFA Total ABC** | | **S/. 39,000** | **S/. 240,000** |

### 3.7 Comparacion final: Tradicional vs ABC

#### Tabla 1 - Costeo Tradicional

| Concepto | Pala 350 | Podadora 600 |
|---|---|---|
| Materiales directos | S/. 5,000,000 | S/. 12,000,000 |
| Mano de obra directa | S/. 3,000,000 | S/. 8,000,000 |
| CIFA (tasa S/. 5 x S/. 1 MO) | S/. 15,000,000 | S/. 40,000,000 |
| **Costo total** | **S/. 23,000,000** | **S/. 60,000,000** |
| Unidades producidas | (dato de entrada) | (dato de entrada) |
| Costo unitario | (costo total / unidades) | (costo total / unidades) |
| Precio de venta unitario | (dato de entrada) | (dato de entrada) |
| Margen de rentabilidad | (precio - costo unitario) | (precio - costo unitario) |

#### Tabla 2 - Costeo ABC

| Concepto | Pala 350 | Podadora 600 |
|---|---|---|
| Materiales directos | S/. 5,000,000 | S/. 12,000,000 |
| Mano de obra directa | S/. 3,000,000 | S/. 8,000,000 |
| CIFA ABC | S/. 39,000 | S/. 240,000 |
| **Costo total** | **S/. 8,039,000** | **S/. 20,240,000** |
| Unidades producidas | (dato de entrada) | (dato de entrada) |
| Costo unitario | (costo total / unidades) | (costo total / unidades) |
| Precio de venta unitario | (dato de entrada) | (dato de entrada) |
| Margen de rentabilidad | (precio - costo unitario) | (precio - costo unitario) |

---

## 4. Flujo funcional de la aplicacion

### 4.1 Pantalla de inicio

El usuario elige entre dos opciones:
- **Cargar caso de ejemplo (JOAA):** precarga todos los datos descritos en la seccion 3 y muestra los resultados inmediatamente.
- **Crear nuevo caso:** inicia un flujo guiado para ingresar datos desde cero.

### 4.2 Flujo para nuevo caso (generico)

1. **Definir productos:** el usuario ingresa nombre, costos directos (MO y materiales), unidades producidas y precio de venta unitario para cada producto. Puede agregar tantos productos como necesite.
2. **Definir CIF estimado y base tradicional:** el usuario ingresa el CIF estimado total y la base de asignacion tradicional (ej. mano de obra directa total), para que el sistema calcule la tasa tradicional.
3. **Definir partidas CIF (ABC):** el usuario agrega partidas, cada una con:
   - Nombre de la partida de costos CIF
   - Costo anual
   - Nombre del impulsador de costos
   - Valor anual estimado del impulsador
   - El sistema calcula automaticamente el costo por unidad de impulsador
4. **Asignar consumos de impulsadores:** para cada producto y cada impulsador, el usuario ingresa la cantidad consumida.
5. **Calcular y comparar:** el sistema genera las dos tablas de comparacion (Tradicional vs ABC), mostrando costo total, costo unitario y margen de rentabilidad.

### 4.3 Funcionalidades transversales

- **Validacion de datos:** evitar valores nulos, negativos o inconsistentes antes de calcular.
- **Persistencia:** permitir guardar y cargar casos (archivos locales).
- **Exportacion:** permitir exportar las tablas de resultados a formatos comunes (CSV, PDF o similar).
- **Analisis de sensibilidad:** ver seccion 5.

---

## 5. Analisis de sensibilidad

El sistema debe permitir modificar una o mas variables del caso cargado y recalcular automaticamente para observar el impacto en los resultados.

### Variables que el usuario puede modificar

| Categoria | Variables modificables |
|---|---|
| Costos directos | Mano de obra directa por producto, materiales directos por producto |
| CIF y tasa tradicional | CIF estimado total, base de asignacion tradicional |
| Partidas CIF (ABC) | Costo anual de cualquier partida, valor anual estimado de cualquier impulsador |
| Consumos | Cantidad de cada impulsador consumida por cada producto |
| Produccion y precio | Unidades producidas por producto, precio de venta unitario por producto |

### Visualizacion del analisis

Al modificar cualquier variable, las tablas de comparacion (Tradicional vs ABC) se actualizan inmediatamente, mostrando la variacion en:
- CIFA por producto (en ambos metodos)
- Costo total por producto
- Costo unitario por producto
- Margen de rentabilidad por producto

Se recomienda incluir una indicacion visual del cambio (ej. resaltar celdas que variaron respecto al caso base).

---

## 6. Principios de diseno de interfaz

1. **Sobriedad y profesionalismo:** paleta de colores neutros, tipografia legible, sin elementos distractores.
2. **Textos simples y directos:** lenguaje llano, sin jerga contable innecesaria. Si se usa un termino tecnico, debe estar explicado en contexto.
3. **Termino CIFA consistente:** en toda la interfaz, al referirse a los costos indirectos aplicados a los productos, usar siempre "CIFA", nunca "CIF aplicado" u otras variantes. Diferenciar claramente:
   - **CIF:** el monto total estimado o real de costos indirectos.
   - **CIFA:** la porcion del CIF que se asigna a cada producto.
4. **Formato de tabla de partidas CIF estandar:** siempre usar el formato de 5 columnas definido en la seccion 2.
5. **Guia paso a paso:** el flujo de ingreso de datos debe ser secuencial y claro, evitando abrumar al usuario con demasiados campos simultaneos.

---

## 7. Requisitos de calculo

### 7.1 Costeo tradicional

```
Tasa tradicional = CIF estimado total / Base de asignacion tradicional

CIFA producto X = Costo directo de asignacion de X x Tasa tradicional

Costo total producto X = Materiales directos X + Mano de obra directa X + CIFA X

Costo unitario producto X = Costo total X / Unidades producidas X

Margen de rentabilidad X = Precio de venta unitario X - Costo unitario X
```

### 7.2 Costeo ABC

```
Costo por unidad de impulsador Y = Costo anual partida Y / Valor anual estimado impulsador Y

CIFA parcial (partida Y, producto X) = Consumo impulsador Y por producto X x Costo por unidad de impulsador Y

CIFA ABC producto X = Suma de todos los CIFA parciales del producto X

Costo total producto X = Materiales directos X + Mano de obra directa X + CIFA ABC X

Costo unitario producto X = Costo total X / Unidades producidas X

Margen de rentabilidad X = Precio de venta unitario X - Costo unitario X
```

### 7.3 Validaciones numericas

- Todos los costos deben ser >= 0.
- Los valores anuales estimados de impulsadores deben ser > 0 (evitar division por cero).
- La suma de consumos por impulsador entre todos los productos debe ser <= al valor anual estimado del impulsador (advertencia, no bloqueo).
- Las unidades producidas deben ser > 0 para el calculo de costo unitario.

---

## 8. Restricciones y principios tecnicos

1. **No dependencia de servicios externos:** la aplicacion debe funcionar completamente offline una vez instalada.
2. **Persistencia local:** los casos se guardan en archivos locales (JSON, SQLite o similar).
3. **Separacion de logica e interfaz:** la logica de calculo debe estar desacoplada de la capa de presentacion para facilitar mantenimiento y pruebas.
4. **Idioma:** toda la interfaz, mensajes y etiquetas en espanol.
5. **Moneda:** todos los valores monetarios se expresan en soles peruanos (S/.).

---

## 9. Estructura sugerida del proyecto

```
Sistema_de_costeo_ABC_python/
+-- src/
    +-- modelos/            # Clases de dominio (Producto, PartidaCIF, Impulsador, Caso)
    +-- calculos/           # Logica de costeo tradicional y ABC
    +-- ui/                 # Componentes de interfaz grafica
    +-- persistencia/       # Guardado y carga de casos
    +-- datos/              # Datos precargados del caso JOAA
+-- tests/
+-- AGENTS.md
+-- README.md
```
