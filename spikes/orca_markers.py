"""Hito 0, comprobación 3: inventario de marcadores en G-code exportado de Orca.

Uso: uv run python -I spikes/orca_markers.py tests/fixtures/*.gcode
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

COMMENT = re.compile(r"^;\s*([A-Za-z_ ]+?)\s*[:=]")
COMMANDS = (
    "M486",
    "EXCLUDE_OBJECT",
    "M106",
    "M107",
    "M104",
    "M109",
    "M140",
    "M190",
    "G92",
    "M82",
    "M83",
)


def scan(path: Path) -> None:
    comments: Counter[str] = Counter()
    commands: Counter[str] = Counter()
    first_examples: dict[str, str] = {}
    with path.open(encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if line.startswith(";"):
                m = COMMENT.match(line)
                key = m.group(1).strip() if m else line[:30]
                comments[key] += 1
                first_examples.setdefault(key, line[:100])
            else:
                for cmd in COMMANDS:
                    if line.startswith(cmd):
                        commands[cmd] += 1
                        first_examples.setdefault(cmd, line[:100])
    print(f"\n== {path.name} ==")
    print("Comandos:")
    for cmd, n in commands.most_common():
        print(f"  {cmd:<16} {n:>7}   ej.: {first_examples[cmd]}")
    print("Comentarios más frecuentes:")
    for key, n in comments.most_common(25):
        print(f"  {key[:30]:<30} {n:>7}   ej.: {first_examples[key]}")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    for name in argv:
        scan(Path(name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
