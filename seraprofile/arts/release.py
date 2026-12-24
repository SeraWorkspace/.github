from __future__ import annotations

from html import escape

from ..svg import Point, delay, fade, group, line, num, path, rect, smooth, text
from ..theme import CANVAS, FONTS
from .base import Drawing, register
from .trend import Trend


@register("release")
class Launch(Trend):
    values = (30, 34, 31, 42, 40, 51, 48, 60, 72, 69, 88, 118)
    x0 = 720.0
    base = 262.0

    def trail(self) -> list[Point]:
        return [
            (self.x0 + index * 40, self.base - value * 1.5)
            for index, value in enumerate(self.values)
        ]

    def area(self, curve: str, pairs: list[Point]) -> str:
        return f"{curve}L{num(pairs[-1][0])} {self.base}L{num(pairs[0][0])} {self.base}Z"

    def callout(self, point: Point) -> str:
        lx, ly = point
        label = self.scene.values.get("release_tag", "new release")
        box_width = max(96.0, len(label) * 8.6 + 28)
        bx = min(lx - box_width / 2, CANVAS.width - box_width - 24)

        stem = line(
            x1=num(lx),
            y1=num(ly - 10),
            x2=num(lx),
            y2=num(ly - 34),
            stroke=self.accent(1),
            stroke_width="1.5",
            stroke_dasharray="3 3",
        )

        badge = rect(
            x=num(bx),
            y=num(ly - 68),
            width=num(box_width),
            height="32",
            rx="8",
            fill=self.palette.ink,
        )

        caption = text(
            escape(label),
            x=num(bx + box_width / 2),
            y=num(ly - 47),
            text_anchor="middle",
            font_family=FONTS["mono"],
            font_size="14",
            font_weight="600",
            fill=self.palette.bg,
        )

        return group(
            stem,
            badge,
            caption,
            class_="fd",
            style=delay(2.4),
        )

    def draw(self) -> Drawing:
        pairs = self.trail()
        curve = smooth(pairs)
        color = self.accent(0)

        body = (
            fade("ra", color, strength=".25"),
            self.gridlines((704, 1200), (112, 156, 200, 244)),
            path(
                class_="fd",
                d=self.area(curve, pairs),
                fill="url(#ra)",
                style=delay(1.2),
            ),
            path(
                class_="dr",
                pathLength="1",
                d=curve,
                fill="none",
                stroke=color,
                stroke_width="2.8",
                stroke_linecap="round",
            ),
            self.markers(
                pairs[:-1],
                radius="3",
                color=color,
                start=0.3,
                step=0.18,
            ),
            self.beacon(pairs[-1], pulse="7", core="6"),
            self.callout(pairs[-1]),
            self.baseline((704, 1200), 268, 12),
        )

        return Drawing(body="".join(body))
