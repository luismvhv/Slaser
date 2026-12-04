# Slaser — Especificación

Versión 0.1 del documento · 2026-12-04

Slaser convierte una Ender 3 S1 Pro con un láser Laser Tree LT-40W-AA en una máquina que imprime y graba en un mismo trabajo. Se compone de un núcleo en Python independiente de OrcaSlicer (`slaser_core`) y un plugin de OrcaSlicer 2.5 (`slaser_orca`) que solo traduce entre Orca y el núcleo.

Documentos de referencia (fuera del repositorio):

- Plan de desarrollo: https://claude.ai/artifact/XxFjqKmwU7Ri9bLvBpJUua
- Informe de hardware y firmware: https://claude.ai/artifact/MgM6Bv3QGcxuXXBGwEXGu9

## 1. Alcance

### 1.1 Modos

| Modo | Entrada | Salida |
| --- | --- | --- |
| `print` | G-code de OrcaSlicer | El mismo G-code con las protecciones láser (`M5`, `M9`) y validado |
| `laser` | Contenido (texto, SVG, PNG/JPG) + material + base | G-code láser con offset, foco y límites aplicados |
| `hybrid` | G-code de Orca + uno o varios eventos láser | Un único G-code que intercala impresión y grabado |

### 1.2 Evento láser

| Campo | Valores | Por defecto |
| --- | --- | --- |
| `content` | `text` (cadena, fuente, tamaño mm), `svg` (ruta), `image` (ruta PNG/JPG) | — |
| `operation` | `raster`, `contour`, `fill` (hatch), `frame` | `raster` para imagen, `contour` para SVG y texto |
| `when` | `end` · `after_layer: N` · `at_z: mm` | `end` |
| `pause` | `none` · `before` · `after` | `none` |
| `anchor` | `object` (nombre de objeto + `center`/`min`/`max` de su huella) o `bed` | `object`, `center` |
| `offset` | `{x, y}` mm respecto al ancla | `{0, 0}` |
| `rotation` | grados | `0` |
| `size` | `{w, h}` mm (escala uniforme si solo se da uno) | tamaño natural |
| `surface_z` | `auto` (Z de la capa del evento) o mm | `auto` |
| `material` | clave de `materials.yaml` | — (obligatorio) |
| `hotend` | `keep` · `standby` · `off` | `standby` si queda impresión después, `off` si `when: end` |

### 1.3 Altura del cabezal

```
Z_boquilla = surface_z + (laser.f_mm - laser.h_mm) + material.focus_mm
```

- `h_mm`: altura del punto más bajo del láser sobre la punta de la boquilla (objetivo 2,0 mm).
- `f_mm`: distancia de foco bajo ese punto (≈7 mm, se mide con la rampa de foco).
- `focus_mm`: corrección por material (negativa para cortar).
- El usuario nunca introduce la Z a mano.

### 1.4 Coordenadas y offset

- El G-code láser se genera en coordenadas de cama del **punto de trabajo del láser**.
- El compositor convierte a coordenadas de boquilla: `X_boquilla = X_laser - laser.offset.x`, y lo mismo en Y.
- Área alcanzable por el láser: `[bed.x_min + offset.x, bed.x_max + offset.x] ∩ [bed.x_min, bed.x_max]` (y lo mismo en Y).

## 2. Configuración

Dos archivos YAML versionados en `profiles/`, validados con pydantic. Unidades: mm, mm/min, °C, % de potencia.

- `machine.yaml`: cama, offset y alturas del láser, modo PWM, aire, velocidades, seguridad (márgenes, temperatura de espera, G-code de pausa).
- `materials.yaml`: por material, `power_pct`, `speed`, `passes`, `line_mm`, `focus_mm`, `air`, `dither`.

Cualquier valor fuera de rango se rechaza al cargar con un mensaje que nombra el campo.

## 3. Lectura del G-code de Orca

- Lexer sin pérdidas: la reescritura de un archivo leído es idéntica byte a byte.
- Índice de capas: número, Z, línea de inicio y fin (marcadores de Orca, documentados en el ADR del hito 0).
- Índice de objetos: nombre y huella XY por capa (etiquetado de objetos activo en Orca).
- Estado de máquina por línea: X, Y, Z, E, F, modo absoluto o relativo (G90/G91, M82/M83), temperaturas objetivo, ventilador.

## 4. Motor láser

Interfaz `LaserEngine.generate(content, operation, material, area) -> LaserProgram`.

- `LaserProgram`: lista de segmentos en mm `(x0, y0, x1, y1, power_pct)` más los viajes, independiente del dialecto.
- Backends: `rayforge` (según ADR del hito 0) y `native` (texto, SVG de contorno, raster Floyd-Steinberg).
- Codificador Marlin: `M3 I` al inicio del bloque, `G1 ... S<0-255>` en los segmentos de corte, `G0` en los viajes, sobrebarrido en raster, `M5` al final.

## 5. Compositor

- Inserta cada evento en su punto (`end`, después de la capa N o en la primera capa con Z ≥ `at_z`).
- Transición impresión → láser: `M400`, retracción, ventilador de capa a 0, hotend según `hotend`, subida a Z segura, viaje, Z de foco, `M8` si `air`, pausa si `pause: before`.
- Bloque láser delimitado por `; SLASER_BEGIN <id>` y `; SLASER_END <id>`.
- Transición láser → impresión: `M5`, `M9`, Z segura, recuperar temperatura con espera, purga sobre zona libre, volver a X/Y/Z, `G92 E` al valor previo, ventilador y avance previos.

## 6. Invariantes de seguridad

El validador las comprueba siempre. Si falla una, no se escribe el archivo.

1. Ningún `M3`/`M4` fuera de un bloque `SLASER_BEGIN`/`SLASER_END`.
2. Todo bloque láser termina en `M5`, y el archivo termina con `M5` y `M9`.
3. Dentro de un bloque láser: sin movimiento de E, sin `M106`/`M107`, sin `M109`/`M190`.
4. Todas las coordenadas láser (con el offset aplicado) quedan dentro del área alcanzable.
5. Durante el grabado, la boquilla queda al menos `safety.min_nozzle_clearance_mm` por encima de la superficie más alta de la pieza en esa XY.
6. `S` ≤ `laser.s_max`, y los viajes van con `G0` o `S0`.
7. Tras un bloque láser se restauran exactamente la posición, E, temperatura, ventilador y modo de extrusión previos.

## 7. Plugin de OrcaSlicer

- Paso `psGCodePostProcess`: lee el trabajo (`<proyecto>.slaser.yaml`), llama a `slaser_core.compose` y devuelve el error del validador si lo hay. El plugin no contiene lógica.
- Pestaña «Láser» (HTML + canvas): vista superior de la cama con los objetos (`bounding_box()`), área alcanzable sombreada, eventos arrastrables, selector de `when`, `pause`, material y previsualización.
- Configuración del plugin: rutas de `machine.yaml` y `materials.yaml`.

## 8. CLI

```
slaser compose  --print pieza.gcode --job trabajo.slaser.yaml -o salida.gcode [--dry-run]
slaser validate archivo.gcode
slaser preview  archivo.gcode -o vista.png
slaser calibrate offset|focus|material ...
```

`--dry-run` fuerza `S0` en todo el archivo.

## 9. Criterios de aceptación de la versión 0.1

- Error de posición del grabado < 0,3 mm respecto a la vista de Orca en un cubo de 30 mm.
- Pausa en capa N con inserción de pieza y reanudación sin capa desplazada.
- Modo `print`: impresión idéntica a la de Orca sin Slaser.
- Un reinicio a mitad de bloque láser deja el láser apagado.
