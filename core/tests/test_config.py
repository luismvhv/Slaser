from pathlib import Path

import pytest
from pydantic import ValidationError

from slaser_core.config import Machine, load_machine, load_materials

PROFILES = Path(__file__).resolve().parents[2] / "profiles"


def _machine_dict() -> dict[str, object]:
    return {
        "machine": "test",
        "bed": {
            "x": {"min_mm": 0, "max_mm": 220},
            "y": {"min_mm": 0, "max_mm": 220},
            "z_max_mm": 270,
        },
        "laser": {
            "offset": {"x_mm": 58, "y_mm": 0},
            "h_mm": 2,
            "f_mm": 7,
            "s_max": 255,
            "travel_speed_mm_min": 6000,
            "overscan_mm": 2,
        },
        "safety": {
            "min_nozzle_clearance_mm": 3,
            "standby_temp_c": 150,
            "safe_z_lift_mm": 5,
            "pause_gcode": "M0",
        },
    }


def test_repo_profiles_load() -> None:
    machine = load_machine(PROFILES / "machine.yaml")
    materials = load_materials(PROFILES / "materials.yaml")
    assert machine.nozzle_to_focus_mm == pytest.approx(5.0)
    assert materials.get("pla_oscuro").power_pct == 30


def test_reachable_area_with_laser_right_of_nozzle() -> None:
    area = Machine.model_validate(_machine_dict()).laser_reachable_area()
    assert (area.x.min_mm, area.x.max_mm) == (58, 220)
    assert (area.y.min_mm, area.y.max_mm) == (0, 220)
    assert area.contains(100, 100)
    assert not area.contains(40, 100)


def test_reachable_area_with_laser_left_of_nozzle() -> None:
    data = _machine_dict()
    data["laser"]["offset"]["x_mm"] = -58  # type: ignore[index]
    area = Machine.model_validate(data).laser_reachable_area()
    assert (area.x.min_mm, area.x.max_mm) == (0, 162)


def test_rejects_focus_without_nozzle_clearance() -> None:
    data = _machine_dict()
    data["laser"]["h_mm"] = 5  # type: ignore[index]
    with pytest.raises(ValidationError, match="min_nozzle_clearance_mm"):
        Machine.model_validate(data)


def test_rejects_unknown_fields() -> None:
    data = _machine_dict()
    data["laser"]["potencia"] = 1  # type: ignore[index]
    with pytest.raises(ValidationError):
        Machine.model_validate(data)


def test_unknown_material_lists_known_ones() -> None:
    materials = load_materials(PROFILES / "materials.yaml")
    with pytest.raises(KeyError, match="pla_oscuro"):
        materials.get("madera_magica")
