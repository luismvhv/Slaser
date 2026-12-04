"""Modelos pydantic de `machine.yaml` y `materials.yaml`.

Unidades: mm, mm/min, °C y % de potencia. Cualquier valor fuera de rango se
rechaza al cargar, con un mensaje que nombra el campo.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, RootModel, model_validator


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Range(_Strict):
    """Intervalo cerrado [min_mm, max_mm]."""

    min_mm: float
    max_mm: float

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if self.max_mm <= self.min_mm:
            raise ValueError("max_mm debe ser mayor que min_mm")
        return self


class Area(_Strict):
    """Rectángulo alineado con los ejes, en coordenadas de cama."""

    x: Range
    y: Range

    def contains(self, x_mm: float, y_mm: float) -> bool:
        return self.x.min_mm <= x_mm <= self.x.max_mm and self.y.min_mm <= y_mm <= self.y.max_mm


class Bed(_Strict):
    x: Range
    y: Range
    z_max_mm: float = Field(gt=0, le=1000)


class Offset(_Strict):
    """Posición del punto de trabajo del láser respecto a la boquilla."""

    x_mm: float = Field(ge=-200, le=200)
    y_mm: float = Field(ge=-200, le=200)


class AirAssist(_Strict):
    on_gcode: str = "M8"
    off_gcode: str = "M9"


class Laser(_Strict):
    offset: Offset
    h_mm: float = Field(gt=0, le=20, description="Punto más bajo del láser sobre la boquilla")
    f_mm: float = Field(gt=0, le=60, description="Foco bajo el punto más bajo del láser")
    s_max: int = Field(ge=1, le=1000)
    pwm_mode: Literal["M3_inline"] = "M3_inline"
    air_assist: AirAssist = AirAssist()
    travel_speed_mm_min: float = Field(gt=0, le=30000)
    overscan_mm: float = Field(ge=0, le=20)


class Safety(_Strict):
    min_nozzle_clearance_mm: float = Field(gt=0, le=50)
    standby_temp_c: float = Field(ge=0, le=300)
    safe_z_lift_mm: float = Field(gt=0, le=50)
    pause_gcode: str = Field(min_length=1)


class Machine(_Strict):
    machine: str = Field(min_length=1)
    bed: Bed
    laser: Laser
    safety: Safety

    @model_validator(mode="after")
    def _focus_leaves_clearance(self) -> Self:
        clearance = self.laser.f_mm - self.laser.h_mm
        if clearance < self.safety.min_nozzle_clearance_mm:
            raise ValueError(
                f"Con f_mm={self.laser.f_mm} y h_mm={self.laser.h_mm}, la boquilla quedaría a "
                f"{clearance:.2f} mm del material al grabar, por debajo de "
                f"min_nozzle_clearance_mm={self.safety.min_nozzle_clearance_mm}"
            )
        return self

    @property
    def nozzle_to_focus_mm(self) -> float:
        """Distancia vertical de la punta de la boquilla al foco (SPEC.md §1.3)."""
        return self.laser.f_mm - self.laser.h_mm

    def laser_reachable_area(self) -> Area:
        """Zona de la cama que el punto de trabajo del láser puede alcanzar (SPEC.md §1.4)."""
        bx, by, off = self.bed.x, self.bed.y, self.laser.offset
        x_min = max(bx.min_mm, bx.min_mm + off.x_mm)
        x_max = min(bx.max_mm, bx.max_mm + off.x_mm)
        y_min = max(by.min_mm, by.min_mm + off.y_mm)
        y_max = min(by.max_mm, by.max_mm + off.y_mm)
        return Area(
            x=Range(min_mm=x_min, max_mm=x_max),
            y=Range(min_mm=y_min, max_mm=y_max),
        )


class Material(_Strict):
    power_pct: float = Field(gt=0, le=100)
    speed_mm_min: float = Field(gt=0, le=30000)
    passes: int = Field(default=1, ge=1, le=50)
    line_mm: float | None = Field(default=None, gt=0, le=2, description="Intervalo raster")
    focus_mm: float = Field(default=0.0, ge=-10, le=10)
    air: bool = True
    dither: Literal["floyd", "threshold", "none"] = "floyd"


class Materials(RootModel[dict[str, Material]]):
    model_config = ConfigDict(frozen=True)

    def get(self, name: str) -> Material:
        try:
            return self.root[name]
        except KeyError:
            known = ", ".join(sorted(self.root))
            raise KeyError(f"Material desconocido «{name}». Disponibles: {known}") from None


def _read_yaml(path: Path) -> object:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_machine(path: Path) -> Machine:
    return Machine.model_validate(_read_yaml(path))


def load_materials(path: Path) -> Materials:
    return Materials.model_validate(_read_yaml(path))
