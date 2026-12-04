"""CLI `slaser` (SPEC.md §8). De momento solo comprueba los perfiles."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from slaser_core import __version__
from slaser_core.config import load_machine, load_materials


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="slaser")
    parser.add_argument("--version", action="version", version=f"slaser {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check-profiles", help="valida machine.yaml y materials.yaml")
    check.add_argument("--machine", type=Path, default=Path("profiles/machine.yaml"))
    check.add_argument("--materials", type=Path, default=Path("profiles/materials.yaml"))
    args = parser.parse_args(argv)

    if args.cmd == "check-profiles":
        machine = load_machine(args.machine)
        materials = load_materials(args.materials)
        area = machine.laser_reachable_area()
        print(f"Máquina: {machine.machine}")
        print(f"Boquilla sobre el material al grabar: {machine.nozzle_to_focus_mm:.2f} mm")
        print(
            f"Área alcanzable por el láser: X {area.x.min_mm:g}-{area.x.max_mm:g} mm, "
            f"Y {area.y.min_mm:g}-{area.y.max_mm:g} mm"
        )
        print(f"Materiales: {', '.join(sorted(materials.root))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
