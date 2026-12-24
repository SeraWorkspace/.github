from __future__ import annotations

import math
from dataclasses import dataclass

from ..common import records
from ..styles import Motion
from ..svg import circle, delay, group, line, num, rect
from ..theme import CANVAS
from .base import Art, Drawing, register


@dataclass(frozen=True, slots=True)
class Burst:
    x: int
    y: int
    radius: int
    accent: int
    start: float


BURSTS = records(
    Burst,
    (820, 104, 62, 1, 0.0),
    (1010, 88, 66, 2, 1.2),
    (1170, 128, 52, 3, 2.3),
    (930, 168, 40, 1, 2.9),
)


@register("new-year")
class Fireworks(Art):
    street = 292
    rays = 18
    tower_widths = (18, 22, 26, 30)

    motions = (
        Motion(
            "fw",
            "3.6s cubic-bezier(.1,.7,.3,1) infinite both",
            {
                "0%,30%": {"transform": "scale(.05)", "opacity": "0"},
                "34%": {"opacity": "1"},
                "80%": {"opacity": ".85"},
                "100%": {"transform": "scale(1)", "opacity": "0"},
            },
            pivot="center",
        ),
        Motion(
            "rk",
            "3.6s cubic-bezier(.3,.6,.4,1) infinite both",
            {
                "0%": {"transform": "translateY(var(--h))", "opacity": "0"},
                "5%": {"opacity": "1"},
                "30%": {"transform": "translateY(0)", "opacity": "1"},
                "33%,100%": {"opacity": "0"},
            },
        ),
    )

    def windows(self, x: float, width: int, height: float) -> str:
        lit = []

        for row in range(int(height // 16)):
            if self.rng.random() >= 0.35:
                continue

            lit.append(
                rect(
                    class_="tw",
                    x=num(x + width / 2 - 2),
                    y=num(self.street - height + 8 + row * 16),
                    width="4",
                    height="5",
                    fill=self.accent(1),
                    opacity=".8",
                    style=delay(self.rng.uniform(0, 3), digits=1),
                )
            )

        return "".join(lit)

    def skyline(self) -> str:
        towers = []
        x = 660.0
        index = 0

        while x < CANVAS.width - 20:
            width = self.rng.choice(self.tower_widths)
            height = self.rng.uniform(26, 96)

            towers.append(
                rect(
                    class_="gy",
                    x=num(x),
                    y=num(self.street - height),
                    width=width,
                    height=num(height),
                    rx="2",
                    fill=self.accent(0),
                    opacity=f"{0.3 + (index % 3) * 0.12:.2f}",
                    style=delay(0.03 * index),
                )
            )

            towers.append(self.windows(x, width, height))
            x += width + 6
            index += 1

        return "".join(towers)

    def spokes(self, burst: Burst, order: int, color: str) -> str:
        spokes = []

        for ray in range(self.rays):
            angle = ray * math.tau / self.rays
            cos, sin = math.cos(angle), math.sin(angle)
            length = burst.radius * (0.7 + 0.3 * ((ray * 7 + order * 3) % 5) / 4)
            inner = burst.radius * 0.22

            spokes.append(
                line(
                    x1=num(burst.x + inner * cos),
                    y1=num(burst.y + inner * sin),
                    x2=num(burst.x + length * cos),
                    y2=num(burst.y + length * sin),
                )
            )

            if ray % 2 == 0:
                spokes.append(
                    circle(
                        cx=num(burst.x + (length + 7) * cos),
                        cy=num(burst.y + (length + 7) * sin),
                        r="2.2",
                        stroke="none",
                        fill=color,
                    )
                )

        return "".join(spokes)

    def burst(self, burst: Burst, order: int) -> str:
        color = self.accent(burst.accent)
        rise = self.street - burst.y

        rocket = line(
            class_="rk",
            opacity="0",
            x1=burst.x,
            y1=burst.y,
            x2=burst.x,
            y2=burst.y + 22,
            stroke=color,
            stroke_width="2",
            stroke_linecap="round",
            style=f"--h:{num(rise)}px;{delay(burst.start, digits=1)}",
        )

        bloom = group(
            self.spokes(burst, order, color),
            circle(
                cx=burst.x,
                cy=burst.y,
                r=num(burst.radius),
                fill="none",
                stroke="none",
            ),
            class_="fw",
            stroke=color,
            stroke_width="2.4",
            stroke_linecap="round",
            style=delay(burst.start),
        )

        return rocket + bloom

    def sparkle(self, x: float, y: float, index: int) -> str:
        return circle(
            class_="tw",
            cx=num(x),
            cy=num(y),
            r=1.2 if index % 3 else 1.8,
            fill=self.palette.ink,
            opacity=".5",
            style=delay(self.rng.uniform(0, 3), digits=1),
        )

    def draw(self) -> Drawing:
        skyline = self.skyline()
        bursts = "".join(self.burst(burst, order) for order, burst in enumerate(BURSTS))
        sparkle = self.scatter(26, (640, 10, CANVAS.width, 200), self.sparkle)

        body = (
            sparkle,
            bursts,
            skyline,
            self.baseline((660, 1260), 296, 15),
        )

        return Drawing(css=self.css, body="".join(body))
