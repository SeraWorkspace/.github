from __future__ import annotations

from collections.abc import Iterable

from ..svg import Point, circle, delay, num
from .base import Art


class Trend(Art):
    def markers(
        self,
        pairs: Iterable[Point],
        *,
        radius: str,
        color: str,
        start: float,
        step: float,
    ) -> str:
        return "".join(
            circle(
                class_="fd",
                cx=num(x),
                cy=num(y),
                r=radius,
                fill=self.palette.bg,
                stroke=color,
                stroke_width="2",
                style=delay(start + step * index),
            )
            for index, (x, y) in enumerate(pairs)
        )

    def beacon(self, point: Point, *, pulse: str, core: str) -> str:
        x, y = point
        color = self.accent(1)

        ring = circle(
            class_="pl",
            cx=num(x),
            cy=num(y),
            r=pulse,
            fill=color,
            style=delay(2.4),
        )

        dot = circle(
            class_="fd",
            cx=num(x),
            cy=num(y),
            r=core,
            fill=color,
            stroke=self.palette.bg,
            stroke_width="2",
            style=delay(2.2),
        )

        return ring + dot
