import xml.etree.ElementTree as ET
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons3d"
EXPECTED = {
    "router.svg",
    "l3-switch.svg",
    "l2-switch.svg",
    "server.svg",
    "pc.svg",
    "laptop.svg",
    "wlc.svg",
    "ap.svg",
    "cloud.svg",
    "ups.svg",
}
SVG_NS = "{http://www.w3.org/2000/svg}"


def test_icon_set_is_complete():
    assert {path.name for path in ICON_DIR.glob("*.svg")} == EXPECTED


def test_each_icon_is_self_contained():
    for path in ICON_DIR.glob("*.svg"):
        root = ET.parse(path).getroot()
        assert root.attrib["viewBox"] == "0 0 128 128"
        assert not root.findall(f".//{SVG_NS}image")
        assert not root.findall(f".//{SVG_NS}use")
