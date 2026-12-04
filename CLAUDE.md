# CLAUDE.md — reglas para trabajar en Slaser

Slaser genera G-code que enciende un láser de clase 4 (5 W, 450 nm). Un error puede quemar material, la cama o la vista de alguien. La seguridad va por delante de cualquier funcionalidad.

## Antes de cambiar nada

1. Lee `SPEC.md`. Si lo que se pide contradice la especificación, para y pregunta.
2. Trabaja siempre en una rama `hito-N/tema` y termina en un pull request. Nunca hagas commit directo en `main`.
3. Un cambio por PR. El PR dice qué hito y qué criterio de salida cubre.

## Reglas que no se rompen

- **Invariantes (`SPEC.md` §6):** no se pueden relajar, quitar ni saltar sin un ADR nuevo en `docs/adr/` aprobado por Luis.
- **El plugin no tiene lógica:** todo lo que decide algo vive en `core/`. `orca_plugin/` solo traduce entre Orca y `slaser_core`.
- **`core/` no importa nada de Orca ni de GTK.** Debe poder instalarse y probarse con `uv` en cualquier máquina.
- **Primero la prueba** en `core/src/slaser_core/validate/` y `compose/`: escribe la prueba que falla, después el código.
- **Golden:** los archivos de `tests/golden/` solo se regeneran cuando Luis lo pide en el PR. Si un cambio altera un golden, explícalo en el PR con el diff.
- **Nada de valores mágicos:** todo parámetro físico (offsets, alturas, potencias, velocidades, temperaturas) sale de `machine.yaml` o `materials.yaml`.
- **Unidades:** mm, mm/min, °C, % de potencia. El nombre de cada campo lleva su unidad cuando no es obvia (`h_mm`, `speed_mm_min`).
- **Nunca** generes `M3`/`M4` fuera de un bloque `; SLASER_BEGIN`/`; SLASER_END`.

## Comandos

```
uv sync                          # instala el entorno de trabajo
uv run ruff check .              # lint
uv run ruff format --check .     # formato
uv run mypy                      # tipos (estricto en core/)
uv run pytest                    # pruebas
```

La CI ejecuta lo mismo. No se fusiona nada en rojo.

## Estructura

- `core/src/slaser_core/`: `config`, `gcode`, `laser`, `compose`, `validate`, `calibrate`, `preview`, `cli`.
- `orca_plugin/`: plugin de OrcaSlicer 2.5 (wheel `slaser_orca`).
- `profiles/`: `machine.yaml` y `materials.yaml` de la máquina de Luis.
- `tests/fixtures/`: G-code real exportado de Orca con el perfil de Luis. No se edita a mano.
- `tests/golden/`: salidas esperadas revisadas.
- `spikes/`: experimentos del hito 0. No es código de producto.
- `firmware/`: cambios de configuración de Marlin y guía de compilación.
- `docs/adr/`: una decisión por archivo, numeradas.

## Estilo

- Python 3.12, tipado completo, `dataclass(frozen=True)` o modelos pydantic para los datos.
- Funciones puras siempre que se pueda. La E/S de archivos solo en `cli` y en el plugin.
- Mensajes de error y documentación en español. Identificadores en inglés.
