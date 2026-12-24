from __future__ import annotations

import math

from ..svg import Point, num, polygon

SHAPES = {
    "flame": "c-7 -6 -6 -14 0 -22c6 8 7 16 0 22z",
    "ember": "c-3 -3 -3 -8 0 -12c3 4 3 9 0 12z",
    "heart": "M0 6C-12 -6 -6 -16 0 -8C6 -16 12 -6 0 6Z",
    "wings": (
        "M0 0c-8 -10 -18 -10 -26 -4c6 0 9 4 9 8c-4 -2 -8 -2 -10 2c8 -1 16 0 27 -6z"
        "M0 0c8 -10 18 -10 26 -4c-6 0 -9 4 -9 8c4 -2 8 -2 10 2c-8 -1 -16 0 -27 -6z"
    ),
    "cloud": "q18 -22 36 0q18 -22 36 0",
}


def star(center: Point, outer: float, inner: float, tips: int = 5) -> str:
    cx, cy = center
    corners = []

    for index in range(tips * 2):
        radius = outer if index % 2 == 0 else inner
        angle = -math.pi / 2 + index * math.pi / tips
        corners.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))

    return polygon(corners)


def wedge(center: Point, radius: float, sweep: tuple[float, float]) -> str:
    cx, cy = center
    start, end = sweep
    a0, a1 = math.radians(start - 90), math.radians(end - 90)
    large = 1 if end - start > 180 else 0

    rim_start = f"{num(cx + radius * math.cos(a0))} {num(cy + radius * math.sin(a0))}"
    rim_end = f"{num(cx + radius * math.cos(a1))} {num(cy + radius * math.sin(a1))}"

    return f"M{cx} {cy}L{rim_start}A{radius} {radius} 0 {large} 1 {rim_end}Z"


def egg(center: Point, size: tuple[float, float]) -> str:
    cx, cy = center
    width, height = size
    corners = []

    for index in range(48):
        t = index / 48 * math.tau
        x = math.sin(t) * width / 2 * (1 - 0.12 * math.cos(t))
        y = -math.cos(t) * height / 2
        corners.append((cx + x, cy + y))

    return polygon(corners)


def heart(cx: float, cy: float, scale: float, samples: int = 60) -> list[Point]:
    curve = []

    for index in range(samples + 1):
        t = index / samples * math.tau
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        curve.append((cx + x * scale, cy - y * scale))

    return curve
