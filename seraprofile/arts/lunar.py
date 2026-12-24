from __future__ import annotations

from dataclasses import dataclass

from ..common import records
from ..styles import Motion
from ..svg import circle, group, lag, line, num, path, rect
from .base import Art, Drawing, register
from .shapes import SHAPES


@dataclass(frozen=True, slots=True)
class Lantern:
    x: int
    drop: int
    size: float

    @property
    def width(self) -> float:
        return 58 * self.size

    @property
    def height(self) -> float:
        return 70 * self.size


LANTERNS = records(
    Lantern,
    (760, 96, 0.8),
    (860, 160, 1.0),
    (970, 118, 1.15),
    (1080, 186, 0.95),
    (1180, 132, 0.85),
)

CLOUDS = ((700, 280), (1140, 268), (900, 296))


@register("lunar-new-year")
class Lanterns(Art):
    motions = (
        Motion(
            "ln",
            "4.5s ease-in-out infinite alternate",
            {
                "from": {"transform": "rotate(-3.5deg)"},
                "to": {"transform": "rotate(3.5deg)"},
            },
        ),
        Motion(
            "up",
            "7s linear infinite",
            {
                "from": {"transform": "translateY(40px)", "opacity": "0"},
                "20%": {"opacity": ".9"},
                "to": {"transform": "translateY(-200px)", "opacity": "0"},
            },
        ),
    )

    def ribs(self, lantern: Lantern) -> str:
        x, top, w, h = lantern.x, lantern.drop, lantern.width, lantern.height

        return "".join(
            path(
                d=(
                    f"M{num(x + k * w * 0.18)} {num(top + 4)}"
                    f"Q{num(x + k * w * 0.34)} {num(top + h / 2)} "
                    f"{num(x + k * w * 0.18)} {num(top + h - 4)}"
                ),
                fill="none",
                stroke=self.accent(1),
                stroke_width="1.2",
                opacity=".55",
            )
            for k in (-1, 0, 1)
        )

    def cap(self, lantern: Lantern, y: float) -> str:
        return rect(
            x=num(lantern.x - lantern.width * 0.22),
            y=num(y),
            width=num(lantern.width * 0.44),
            height="8",
            rx="2",
            fill=self.accent(1),
        )

    def lantern(self, lantern: Lantern, index: int) -> str:
        x, top, size = lantern.x, lantern.drop, lantern.size
        w, h = lantern.width, lantern.height
        gold = self.accent(1)

        cord = line(
            x1=x,
            y1="0",
            x2=x,
            y2=num(top - 6),
            stroke=self.palette.muted,
            stroke_width="1.2",
        )

        shell = rect(
            x=num(x - w / 2),
            y=num(top),
            width=num(w),
            height=num(h),
            rx=num(w * 0.42),
            fill=self.accent(0 if index % 2 == 0 else 2),
        )

        tassel = line(
            x1=x,
            y1=num(top + h + 7),
            x2=x,
            y2=num(top + h + 32 * size),
            stroke=gold,
            stroke_width="2.2",
            stroke_linecap="round",
        )

        glow = circle(
            cx=x,
            cy=num(top + h / 2),
            r=num(w * 0.12),
            fill=self.accent(3),
            opacity=".35",
        )

        return group(
            cord,
            self.cap(lantern, top - 7),
            shell,
            self.ribs(lantern),
            self.cap(lantern, top + h - 1),
            tassel,
            glow,
            class_="ln",
            style=f"transform-origin:{x}px 0px;{lag(index * 0.9)}",
        )

    def spark(self, x: float, y: float, index: int) -> str:
        odd = index % 2 == 1

        return circle(
            class_="up",
            cx=num(x),
            cy=num(y),
            r=1.6 if odd else 2.4,
            fill=self.accent(1 if odd else 3),
            style=lag(self.rng.uniform(0, 7)),
        )

    def clouds(self) -> str:
        return "".join(
            path(
                d=f"M{x} {y}{SHAPES['cloud']}",
                fill="none",
                stroke=self.accent(1),
                stroke_width="2",
                opacity=".35",
            )
            for x, y in CLOUDS
        )

    def draw(self) -> Drawing:
        lanterns = "".join(self.lantern(lantern, index) for index, lantern in enumerate(LANTERNS))
        sparks = self.scatter(18, (680, 230, 1260, 320), self.spark)

        axis = line(
            x1="700",
            y1="1.5",
            x2="1250",
            y2="1.5",
            stroke=self.accent(1),
            stroke_width="3",
        )

        return Drawing(css=self.css, body=axis + self.clouds() + sparks + lanterns)
