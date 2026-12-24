from __future__ import annotations

from ..styles import flame
from ..svg import delay, group, lag, num, path, rect
from .base import Drawing, register
from .effects import Celebration
from .shapes import SHAPES

TIERS = ((300, 52, 0), (226, 46, 2), (150, 40, 0))


@register("anniversary")
class Cake(Celebration):
    confetti = 30
    cx = 990.0
    base = 272.0
    spread = 22.0
    motions = (flame(".8s"),)

    @property
    def years(self) -> int:
        return max(1, int(self.scene.values.get("years", "1") or 1))

    def drips(self, left: float, y: float, width: int) -> str:
        return "".join(
            rect(
                x=num(left + 10 + k * (width - 20) / 8),
                y=num(y),
                width="10",
                height=8 + (k * 5) % 11,
                rx="5",
                fill=self.accent(1),
            )
            for k in range(9)
        )

    def layers(self) -> tuple[str, float]:
        layers = []
        y = self.base

        for index, (width, height, accent) in enumerate(TIERS):
            y -= height
            left = self.cx - width / 2

            layers.append(
                group(
                    rect(
                        x=num(left),
                        y=num(y),
                        width=width,
                        height=height,
                        rx="4",
                        fill=self.accent(accent),
                    ),
                    rect(
                        x=num(left),
                        y=num(y),
                        width=width,
                        height="6",
                        rx="3",
                        fill=self.accent(1),
                    ),
                    self.drips(left, y, width),
                    class_="gy",
                    style=delay(0.2 * index),
                )
            )

        return "".join(layers), y

    def candles(self, top: float) -> str:
        count = min(self.years, 9)
        candles = []

        for index in range(count):
            x = self.cx - (count - 1) * self.spread / 2 + index * self.spread

            wax = rect(
                x=num(x - 4),
                y=num(top - 34),
                width="8",
                height="34",
                rx="2",
                fill=self.accent(3),
            )

            fire = path(
                class_="fm",
                d=f"M{num(x)} {num(top - 36)}{SHAPES['flame']}",
                fill=self.accent(1),
                style=lag(index * 0.17, digits=2),
            )

            candles.append(
                group(
                    wax,
                    fire,
                    class_="fd",
                    style=delay(0.8 + 0.1 * index),
                )
            )

        return "".join(candles)

    def front(self) -> Drawing:
        cake, top = self.layers()

        body = (
            self.gridlines((800, 1180), (100, 150, 200)),
            cake,
            self.candles(top),
            self.baseline((800, 1180), self.base, 10),
        )

        return Drawing(css=self.css, body="".join(body))
