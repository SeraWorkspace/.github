from __future__ import annotations

from ..styles import GROW, Motion
from ..svg import Point, delay, fade, num, path, rect, smooth
from .base import Drawing, register
from .trend import Trend


@register("default")
class Growth(Trend):
    values = (38, 52, 47, 66, 58, 74, 69, 88, 81, 97, 104, 122)
    x0 = 720.0
    base = 266.0
    width = 26.0
    gap = 14.0
    scale = 1.55

    motions = (
        Motion(
            "br",
            "5s ease-in-out 1.4s infinite alternate",
            {"to": {"transform": "scaleY(.94)"}},
            layers=(f"gy {GROW}",),
        ),
    )

    def bars(self) -> tuple[str, list[Point]]:
        bars = []
        tops = []
        last = len(self.values) - 1

        for index, value in enumerate(self.values):
            x = self.x0 + index * (self.width + self.gap)
            height = value * self.scale
            tops.append((x + self.width / 2, self.base - height - 18))

            bars.append(
                rect(
                    class_="gy br",
                    x=num(x),
                    y=num(self.base - height),
                    width=num(self.width),
                    height=num(height),
                    rx="3",
                    fill=self.accent(0 if index < last else 1),
                    opacity=f"{0.35 + 0.05 * index:.2f}",
                    style=delay(0.05 * index),
                )
            )

        return "".join(bars), tops

    def area(self, curve: str, tops: list[Point]) -> str:
        floor = num(self.base)
        return f"{curve}L{num(tops[-1][0])} {floor}L{num(tops[0][0])} {floor}Z"

    def draw(self) -> Drawing:
        bars, tops = self.bars()
        curve = smooth(tops)
        color = self.accent(2)

        body = (
            self.gridlines((700, 1220), (106, 146, 186, 226)),
            fade("ar", color, strength=".22"),
            bars,
            path(
                class_="fd",
                d=self.area(curve, tops),
                fill="url(#ar)",
                style=delay(1.2),
            ),
            path(
                class_="dr",
                pathLength="1",
                d=curve,
                fill="none",
                stroke=color,
                stroke_width="2.6",
                stroke_linecap="round",
                style=delay(0.5),
            ),
            self.markers(
                tops[:-1],
                radius="3.2",
                color=color,
                start=1.4,
                step=0.08,
            ),
            self.beacon(tops[-1], pulse="6", core="5.5"),
            self.baseline((706, 1214), 272, 12),
        )

        return Drawing(css=self.css, body="".join(body))
