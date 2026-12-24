from __future__ import annotations

from ..styles import Motion
from ..svg import Point, circle, delay, group, lag, line, num, path, polygon
from .base import Art, Drawing, register
from .shapes import SHAPES, heart

TICKS = tuple(k for k in range(-4, 5) if k)


@register("valentines")
class Heart(Art):
    cx = 990.0
    cy = 156.0
    scale = 7.0

    motions = (
        Motion(
            "hb",
            "1.6s ease-in-out 3s infinite",
            {
                "0%,40%,100%": {"transform": "scale(1)"},
                "12%": {"transform": "scale(1.07)"},
                "24%": {"transform": "scale(.98)"},
                "32%": {"transform": "scale(1.04)"},
            },
            pivot="center",
        ),
        Motion(
            "fl",
            "9s linear infinite",
            {
                "from": {"transform": "translateY(60px)", "opacity": "0"},
                "15%": {"opacity": ".6"},
                "to": {"transform": "translateY(-260px)", "opacity": "0"},
            },
        ),
    )

    def markers(self, samples: list[Point]) -> str:
        return "".join(
            circle(
                class_="fd",
                cx=num(x),
                cy=num(y),
                r="2.6",
                fill=self.accent(0),
                style=delay(0.8 + index * 0.03),
            )
            for index, (x, y) in enumerate(samples[:-1])
            if index % 3 == 0
        )

    def ticks(self) -> str:
        cx, cy, scale = self.cx, self.cy, self.scale

        across = (
            line(
                x1=num(cx + k * 4 * scale),
                y1=num(cy - 3),
                x2=num(cx + k * 4 * scale),
                y2=num(cy + 3),
            )
            for k in TICKS
        )

        down = (
            line(
                x1=num(cx - 3),
                y1=num(cy + k * 4 * scale),
                x2=num(cx + 3),
                y2=num(cy + k * 4 * scale),
            )
            for k in TICKS
        )

        return "".join(across) + "".join(down)

    def axes(self) -> str:
        cx, cy = self.cx, self.cy

        return group(
            line(
                x1=num(cx - 150),
                y1=cy,
                x2=num(cx + 150),
                y2=cy,
            ),
            line(
                x1=cx,
                y1="22",
                x2=cx,
                y2="298",
            ),
            self.ticks(),
            stroke=self.palette.muted,
            stroke_width="1",
            opacity=".5",
        )

    def floater(self, x: float, y: float, index: int) -> str:
        size = 0.42 if index % 2 else 0.6

        return path(
            class_="fl",
            transform=f"translate({num(x)} {num(y)}) scale({size})",
            d=SHAPES["heart"],
            fill=self.accent(1),
            style=lag(self.rng.uniform(0, 9)),
        )

    def draw(self) -> Drawing:
        samples = heart(self.cx, self.cy, self.scale)
        outline = polygon(samples)
        floating = self.scatter(12, (680, 200, 1260, 320), self.floater)
        color = self.accent(0)

        beat = group(
            path(
                class_="fd",
                d=outline,
                fill=color,
                opacity=".12",
                style=delay(2.2),
            ),
            path(
                class_="dr",
                pathLength="1",
                d=outline,
                fill="none",
                stroke=color,
                stroke_width="2.6",
                stroke_linejoin="round",
                style=delay(0.2),
            ),
            self.markers(samples),
            class_="hb",
        )

        return Drawing(css=self.css, body=floating + self.axes() + beat)
