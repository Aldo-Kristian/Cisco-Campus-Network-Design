from __future__ import annotations

Point = tuple[float, float]


def orthogonalize(points: list[Point], first: str = "v") -> list[Point]:
    """Insert elbows so every segment is horizontal or vertical."""
    if len(points) < 2:
        return points
    result: list[Point] = [points[0]]
    for target in points[1:]:
        start = result[-1]
        if abs(start[0] - target[0]) < 1e-9 or abs(start[1] - target[1]) < 1e-9:
            result.append(target)
            continue
        if first == "h":
            elbow = (target[0], start[1])
        else:
            elbow = (start[0], target[1])
        result.append(elbow)
        result.append(target)
    return result
