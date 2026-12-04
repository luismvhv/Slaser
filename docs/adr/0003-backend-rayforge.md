# 0003. Cómo usar Rayforge sin GTK

Fecha: 2026-12-04 · Estado: propuesta (falta probarlo en Windows dentro del Python de Orca)

## Contexto

`slaser_core` no puede depender de GTK (ADR 0001). Rayforge 1.14.0 declara `PyGObject` como dependencia obligatoria, y PyGObject no se puede compilar sin las librerías de sistema de GTK (`girepository-2.0`). Por tanto, `pip install rayforge` falla en un entorno sin GTK, que es justo el caso del Python incluido en OrcaSlicer.

## Prueba realizada (Linux, Python 3.12, sin `gi`)

`spikes/rayforge_import_probe.py` con `rayforge` instalado con `--no-deps` y sus dependencias excepto PyGObject y PyOpenGL:

| Dependencias añadidas | Módulos importables | Con error |
| --- | --- | --- |
| Ninguna de las gráficas | 262 | 53 (piden `cairo` o `pyvips`) |
| `pycairo` + `pyvips` + `pyvips-binary` | **400** | **5** (solo `ui_gtk`, `camera.*`, `shared.gcodeedit`, `shared.util.glib`, que piden `gi`) |

Se importan sin GTK, entre otros: `rayforge.pipeline` (pipeline, stages, transformers), `rayforge.pipeline.encoder.gcode`, `rayforge.machine.models.dialect.marlin` y `rayforge.core.workpiece`.

## Opciones

1. **Importar Rayforge dentro de `slaser_core`.** Se instala con `--no-deps` y una lista explícita de dependencias sin PyGObject. Es lo más directo, pero mete en el Python de Orca dependencias pesadas (opencv, scipy, pymupdf, pyvips) y necesita wheels de `pycairo`, `pyvips`, `raygeo` y `raydriver` para el sistema de Luis.
2. **Rayforge como proceso aparte.** `slaser_core` crea su propio entorno con `uv` y llama a un *worker* que recibe el contenido y el material y devuelve un `LaserProgram` en JSON. El Python de Orca queda limpio. Orca pedirá permiso una vez para lanzar procesos.
3. **Adaptar el código necesario** (MIT) dentro de `slaser_core/laser`. Da el máximo control, pero también el mayor mantenimiento.

## Propuesta

Opción 2 como backend `rayforge`, detrás de la interfaz `LaserEngine`, y el backend `native` mínimo como respaldo. Se confirma cuando:

- [x] hay wheels para Windows x64 de todas las dependencias nativas que necesita sin GTK: `raygeo` 1.76.0 y `raydriver` 1.3.2 (las versiones que fija Rayforge 1.14.0), `pycairo`, `pyvips-binary`, `vtracer` y `opencv-python` (comprobado en PyPI el 2026-12-04);
- [ ] la prueba de importación se repite en Windows (Luis usa Windows);
- [ ] se localiza en Rayforge la API sin interfaz que genera las operaciones (raster, contorno) para un *workpiece* y se codifica en Marlin;
- [ ] el plugin de prueba confirma que Orca permite lanzar un proceso desde el paso `psGCodePostProcess`.
