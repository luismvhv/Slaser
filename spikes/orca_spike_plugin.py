# /// script
# [tool.orcaslicer.plugin]
# name = "Slaser spike"
# description = "Hito 0 de Slaser: comprueba la API de plugins de OrcaSlicer 2.5"
# author = "Slaser"
# version = "0.0.1"
# ///
"""Plugin de prueba del hito 0. No es código de producto.

Escrito a partir de la documentación de plugins de OrcaSlicer 2.5 alpha sin haberlo
podido ejecutar: si algún nombre de la API no coincide, el error aparece en
<data_dir>/log/python_*.log y eso es precisamente lo que queremos averiguar.
"""

import importlib
import sys

import orca

PAGE = """<!doctype html>
<html><body style="font-family: sans-serif; padding: 12px">
<h2>Slaser spike</h2>
<pre id="out">Esperando datos...</pre>
<script>
orca.onMessage(d => document.getElementById('out').textContent = JSON.stringify(d, null, 2));
orca.postMessage({type: 'ready'});
</script>
</body></html>
"""

MARKERS = (
    ";LAYER_CHANGE",
    ";Z:",
    ";TYPE:",
    "; printing object",
    "; stop printing object",
    "EXCLUDE_OBJECT_DEFINE",
    "M486",
)


def _libs() -> dict[str, str]:
    found = {}
    for name in ("numpy", "PIL", "shapely", "yaml", "pydantic"):
        try:
            mod = importlib.import_module(name)
            found[name] = str(getattr(mod, "__version__", "sí"))
        except Exception as exc:
            found[name] = f"no ({type(exc).__name__})"
    return found


def _bbox(obj: object) -> dict[str, object]:
    out: dict[str, object] = {}
    try:
        for i, vol in enumerate(obj.volumes()):
            bb = vol.bounding_box()
            out[f"volumen {i} ({getattr(vol, 'name', '?')})"] = {
                "min": str(bb.min),
                "max": str(bb.max),
                "size": str(bb.size),
            }
        out["instancias"] = [str(inst.offset) for inst in obj.instances()]
    except Exception as exc:
        out["error"] = repr(exc)
    return out


class SpikePage(orca.pages.PagesPluginCapabilityBase):
    def get_name(self):
        return "Slaser spike"

    def get_ui(self):
        return PAGE

    def on_message(self, data):
        if data.get("type") != "ready":
            return
        objects = []
        try:
            for obj in orca.host.model().objects():
                objects.append(_bbox(obj))
        except Exception as exc:
            objects.append({"error": repr(exc)})
        self.post_message(
            {
                "python": sys.version,
                "librerias": _libs(),
                "app": str(orca.host.app_info()),
                "objetos": objects,
            }
        )


class SpikeStamp(orca.slicing.SlicingPipelineCapabilityBase):
    def get_name(self):
        return "Slaser spike stamp"

    def execute(self, ctx):
        if ctx.step != orca.slicing.Step.psGCodePostProcess:
            return orca.ExecutionResult.success()
        counts = dict.fromkeys(MARKERS, 0)
        with open(ctx.gcode_path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                for marker in MARKERS:
                    if line.startswith(marker):
                        counts[marker] += 1
        layer_height = ctx.config_value("layer_height")
        with open(ctx.gcode_path, "a", encoding="utf-8") as fh:
            fh.write("\n; SLASER_SPIKE output_name=" + str(ctx.output_name) + "\n")
            fh.write("; SLASER_SPIKE layer_height=" + str(layer_height) + "\n")
            for marker, n in counts.items():
                fh.write(f"; SLASER_SPIKE {marker!r}={n}\n")
        return orca.ExecutionResult.success("Slaser spike: marcadores contados")


@orca.plugin
class SlaserSpikePlugin(orca.base):
    def register_capabilities(self):
        orca.register_capability(SpikePage)
        orca.register_capability(SpikeStamp)
