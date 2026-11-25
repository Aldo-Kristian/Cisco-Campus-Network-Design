from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _generator():
    path = ROOT / "scripts" / "gen-rack-d2.py"
    spec = importlib.util.spec_from_file_location("rack_d2_generator", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_server_panel_omits_overlapping_internal_caption():
    svg = (ROOT / "assets" / "panels" / "panel-server-2u.svg").read_text()
    assert "2U SERVER" not in svg


def test_multi_u_rack_labels_use_separate_single_line_shapes():
    module = _generator()
    plan = json.loads((ROOT / "data" / "rack-plan.json").read_text())
    for rack_data in plan["racks"]:
        key = rack_data["id"].replace("-", "_")
        text = module.rack(rack_data, key)
        devices = sorted(rack_data["devices"], key=lambda item: item["u"], reverse=True)
        multi = [index for index, item in enumerate(devices) if item["height_u"] > 1]
        assert multi
        assert "\\n" not in text
        for index in multi:
            assert f"lbl{index}a" in text
            assert f"lbl{index}b" in text
