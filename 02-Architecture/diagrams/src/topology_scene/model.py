from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float

    @property
    def left(self) -> float:
        return self.x

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def top(self) -> float:
        return self.y

    @property
    def bottom(self) -> float:
        return self.y + self.h

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + self.w / 2, self.y + self.h / 2)

    def overlaps(self, other: "Box", gap: float = 0.0) -> bool:
        return not (
            self.right + gap <= other.left
            or other.right + gap <= self.left
            or self.bottom + gap <= other.top
            or other.bottom + gap <= self.top
        )

    def contains(self, other: "Box") -> bool:
        return (
            other.left >= self.left
            and other.top >= self.top
            and other.right <= self.right
            and other.bottom <= self.bottom
        )


@dataclass(frozen=True)
class Port:
    id: str
    point: tuple[float, float]
    side: str = "auto"
    direction: str | None = None


@dataclass
class Conduit:
    id: str
    points: list[tuple[float, float]]
    width: float = 24.0
    lane_count: int = 1
    lane_spacing: float = 8.0
    allowed_kinds: list[str] = field(default_factory=list)


@dataclass
class RouteSpec:
    conduits: list[str] = field(default_factory=list)
    lane: int = 0
    entry: tuple[float, float] | None = None
    exit: tuple[float, float] | None = None


@dataclass
class Room:
    id: str
    label: str
    polygon: list[tuple[float, float]]
    fill: str = "#E6F2F2"
    stroke: str = "#64748B"
    label_box: Box | None = None
    label_rail: str = "top"
    label_font_size: float = 22.0


@dataclass
class Device:
    id: str
    icon: str
    room_id: str
    x: float
    y: float
    w: float
    h: float
    label: str
    label_box: Box
    z: float = 0.0
    anchors: dict[str, tuple[float, float]] = field(default_factory=dict)
    label_font_size: float = 20.0
    label_pref: str = "auto"
    ports: dict[str, Port] = field(default_factory=dict)

    @property
    def box(self) -> Box:
        return Box(self.x, self.y, self.w, self.h)

    def anchor(self, name: str) -> tuple[float, float]:
        if name in self.ports:
            return self.ports[name].point
        if name in self.anchors:
            return self.anchors[name]
        if name == "left":
            return (self.x, self.y + self.h / 2)
        if name == "right":
            return (self.x + self.w, self.y + self.h / 2)
        if name == "top":
            return (self.x + self.w / 2, self.y)
        if name == "bottom":
            return (self.x + self.w / 2, self.y + self.h)
        return (self.x + self.w / 2, self.y + self.h / 2)


@dataclass
class Link:
    id: str
    from_id: str
    to_id: str
    from_anchor: str
    to_anchor: str
    kind: str
    label: str | None = None
    points: list[tuple[float, float]] = field(default_factory=list)
    label_box: Box | None = None
    overpass: bool = False
    route: RouteSpec | None = None
    label_lane: int | None = None
    label_font_size: float = 22.0


@dataclass
class Label:
    id: str
    text: str
    box: Box
    font_size: float
    color: str = "#1F2933"
    anchor: str = "start"
    bold: bool = False
    owner_id: str | None = None
    owner_kind: str = "annotation"
    preferred_side: str = "auto"
    fixed: bool = False


@dataclass
class Pipe:
    id: str
    points: list[tuple[float, float]]
    label: str
    label_box: Box | None = None
    font_size: float = 20.0
    label_background: bool = False


@dataclass
class Scene:
    width: int
    height: int
    rooms: list[Room] = field(default_factory=list)
    devices: list[Device] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    labels: list[Label] = field(default_factory=list)
    pipes: list[Pipe] = field(default_factory=list)
    conduits: dict[str, Conduit] = field(default_factory=dict)
