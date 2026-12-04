"""Hito 0, comprobación 2: ¿qué módulos de Rayforge se importan sin GTK?

Uso: uv run --with rayforge python -I spikes/rayforge_import_probe.py
Imprime un resumen por subpaquete. Copia la salida en el issue del hito 0.
"""

from __future__ import annotations

import importlib
import pkgutil
import sys
from collections import Counter


def main() -> int:
    try:
        import rayforge
    except Exception as exc:
        print(f"No se puede importar rayforge: {exc!r}")
        return 1

    try:
        import gi  # noqa: F401

        print("Aviso: PyGObject (gi) está instalado; el resultado no prueba la ausencia de GTK")
    except ImportError:
        print("PyGObject (gi) no está instalado: buen entorno para la prueba")

    ok: list[str] = []
    failed: dict[str, str] = {}
    for info in pkgutil.walk_packages(rayforge.__path__, prefix="rayforge."):
        try:
            importlib.import_module(info.name)
            ok.append(info.name)
        except Exception as exc:
            failed[info.name] = f"{type(exc).__name__}: {exc}"

    print(f"\nrayforge {getattr(rayforge, '__version__', '?')} · Python {sys.version.split()[0]}")
    print(f"Importables: {len(ok)} · Con error: {len(failed)}\n")
    by_pkg = Counter(name.split(".")[1] if "." in name else name for name in ok)
    print("Importables por subpaquete:")
    for pkg, n in sorted(by_pkg.items()):
        print(f"  {pkg}: {n}")
    print("\nErrores (primeros 40):")
    for name, err in list(failed.items())[:40]:
        print(f"  {name}: {err[:140]}")
    interesting = [
        n
        for n in ok
        if any(k in n for k in ("ops", "raster", "encoder", "dialect", "gcode", "pipeline"))
    ]
    print("\nMódulos de trayectorias o G-code importables:")
    for name in interesting:
        print(f"  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
