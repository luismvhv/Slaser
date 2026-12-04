# Hito 0: comprobaciones previas

Nada de esta carpeta es código de producto. Cada comprobación termina en un ADR en `docs/adr/`.

| # | Comprobación | Cómo | Resultado → ADR |
| --- | --- | --- | --- |
| 1 | La API de plugins de OrcaSlicer 2.5 funciona como dice la documentación | Instala `orca_spike_plugin.py` (abajo) y sigue los pasos | `0002-api-orca.md` |
| 2 | El código de trayectorias de Rayforge se importa sin GTK | `uv run --with rayforge python -I spikes/rayforge_import_probe.py` | `0003-backend-rayforge.md` |
| 3 | Marcadores de capa y objeto en el G-code de Orca | Exporta 3 archivos (abajo) y ejecuta `uv run python -I spikes/orca_markers.py tests/fixtures/*.gcode` | `0004-marcadores-orca.md` |
| 4 | Orden de pausa que reanuda bien desde la SD | En la impresora, con el firmware actual (abajo) | `0005-pausa.md` |

## 1. Plugin de prueba en OrcaSlicer 2.5

1. Instala OrcaSlicer 2.5 alpha (pre-release de GitHub). Haz copia de tus perfiles antes.
2. Crea la carpeta `<data_dir>/orca_plugins/slaser_spike/` y copia dentro `orca_spike_plugin.py`.
   `<data_dir>` es la carpeta de configuración de Orca (Ayuda → Mostrar carpeta de configuración).
3. Reinicia Orca, abre la ventana Plugins y activa «Slaser spike».
4. Abre la pestaña «Slaser spike»: debe listar cada objeto de la placa con su caja envolvente y la versión de Python, y decir si `numpy`, `Pillow` y `shapely` están disponibles.
5. Lamina y exporta un G-code: al final del archivo debe aparecer un bloque `; SLASER_SPIKE ...` con el recuento de marcadores.
6. Copia en el issue del hito 0: la versión de Python, lo que muestra la pestaña, el bloque del final del G-code y cualquier error de `<data_dir>/log/python_*.log`.

## 3. Fixtures de Orca

Con tu perfil de la Ender 3 S1 Pro, flavor Marlin 2 y **etiquetado de objetos activado** (Calidad → Etiquetar objetos), exporta a `tests/fixtures/`:

- `cubo_20mm.gcode`: un cubo de 20 mm en el centro.
- `dos_objetos.gcode`: dos cubos de 20 mm separados 60 mm.
- `pieza_alta.gcode`: un cilindro de 20 mm de diámetro y 80 mm de alto.

Guarda también el `.3mf` de cada uno junto al G-code.

## 4. Pausa desde la SD

Con el firmware actual (Creality 2.0.8.15F4) y desde la SD, imprime un cubo pequeño con estas líneas insertadas a mitad (con el «G-code personalizado en la capa» de Orca), una cada vez:

- `M0 Prueba de pausa`
- `M25`
- `M600`

Anota para cada una: si para, qué muestra la pantalla, cómo se reanuda y si la capa siguiente sale desplazada. Con el firmware propio se repetirá la prueba.
