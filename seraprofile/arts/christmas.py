from __future__ import annotations

from ..styles import Motion
from ..svg import Point, circle, delay, glow, group, num, path, rect, smooth
from ..theme import CANVAS
from .base import Art, Drawing, register
from .effects import Snowfall
from .shapes import star

Edge = tuple[float, float, float]

DRIFT = (
    (0.0, 314.0),
    (260.0, 308.0),
    (520.0, 304.0),
    (720.0, 292.0),
    (840.0, 296.0),
    (960.0, 286.0),
    (1080.0, 284.0),
    (1180.0, 290.0),
    (1280.0, 284.0),
)

GROUND = {True: ("#e9eef2", 0.14), False: ("#ffffff", 0.9)}


def bezier(t: float, anchors: tuple[float, float, float]) -> float:
    start, control, end = anchors
    return (1 - t) ** 2 * start + 2 * (1 - t) * t * control + t * t * end


@register("christmas")
class Tree(Art):
    cx = 1000.0
    base = 262.0
    floor = 284.0
    tier = 17.0
    gap = 5.0
    widths = (300, 262, 236, 198, 170, 134, 104, 70, 40)
    gifts = ((-156, 44, 28, 2), (-104, 32, 20, 3), (70, 50, 24, 3), (128, 30, 36, 2))

    motions = (
        Motion(
            "st",
            "3.2s ease-in-out infinite",
            {
                "0%,100%": {"transform": "scale(1) rotate(0)"},
                "50%": {"transform": "scale(1.14) rotate(8deg)"},
            },
            pivot="center",
        ),
        Motion(
            "gl",
            "3.2s ease-in-out infinite",
            {"0%,100%": {"opacity": ".35"}, "50%": {"opacity": ".8"}},
            pivot="center",
        ),
    )

    def tiers(self) -> tuple[str, list[Edge]]:
        tiers = []
        edges = []

        for index, width in enumerate(self.widths):
            y = self.base - (index + 1) * (self.tier + self.gap)
            edges.append((self.cx - width / 2, self.cx + width / 2, y + self.tier / 2))

            tiers.append(
                rect(
                    class_="gx",
                    x=num(self.cx - width / 2),
                    y=num(y),
                    width=width,
                    height=num(self.tier),
                    rx="3",
                    fill=self.accent(index % 2),
                    style=delay(0.08 * index),
                )
            )

        return "".join(tiers), edges

    def swags(self, edges: list[Edge]) -> tuple[str, list[Point]]:
        swags = []
        bulbs = []

        for order, index in enumerate(range(1, len(edges) - 1, 2)):
            left, right, y = edges[index]
            top = y - self.tier / 2
            sag = self.tier + 6

            curve = (
                f"M{num(left + 6)} {num(top + 2)}"
                f"Q{num(self.cx)} {num(top + sag * 2)} {num(right - 6)} {num(top + 2)}"
            )

            swags.append(
                path(
                    class_="dr",
                    pathLength="1",
                    d=curve,
                    fill="none",
                    stroke=self.accent(3),
                    stroke_width="1.8",
                    stroke_linecap="round",
                    style=delay(1.0 + 0.2 * order),
                )
            )

            for step in range(1, 6):
                t = step / 6
                bx = bezier(t, (left + 6, self.cx, right - 6))
                by = bezier(t, (top + 2, top + sag * 2, top + 2))
                bulbs.append((bx, by))

        return "".join(swags), bulbs

    def baubles(self, edges: list[Edge]) -> str:
        baubles = []

        for index, (left, right, y) in enumerate(edges[:-1]):
            if index % 2 == 1:
                continue

            slots = max(1, int((right - left) / 64))

            for slot in range(slots):
                spacing = (slot + 0.5) * (right - left - 32) / slots
                x = left + 16 + spacing + self.rng.uniform(-6, 6)
                even = (index // 2 + slot) % 2 == 0

                baubles.append(
                    circle(
                        class_="tw",
                        cx=num(x),
                        cy=num(y + 7),
                        r=5 if index < 4 else 4,
                        fill=self.accent(2 if even else 3),
                        stroke=self.palette.bg,
                        stroke_width="1.5",
                        style=delay(1.6 + self.rng.uniform(0, 2.8), digits=1),
                    )
                )

        return "".join(baubles)

    def lights(self, bulbs: list[Point]) -> str:
        return "".join(
            circle(
                class_="tw",
                cx=num(x),
                cy=num(y),
                r="2.4",
                fill=self.accent(3),
                style=delay(2.0 + self.rng.uniform(0, 2.4), digits=1),
            )
            for x, y in bulbs
        )

    def trunk(self) -> str:
        return rect(
            class_="gy",
            x=num(self.cx - 14),
            y=num(self.base - 4),
            width="28",
            height=num(self.floor - self.base + 4),
            rx="2",
            fill=self.palette.muted,
        )

    def presents(self) -> str:
        presents = []
        paper = self.palette.bg

        for shift, w, h, accent in self.gifts:
            x = self.cx + shift
            y = self.floor - h

            presents.append(
                group(
                    rect(
                        x=num(x),
                        y=num(y),
                        width=w,
                        height=h,
                        rx="2",
                        fill=self.accent(accent),
                    ),
                    rect(
                        x=num(x + w / 2 - 2.5),
                        y=num(y),
                        width="5",
                        height=h,
                        fill=paper,
                        opacity=".7",
                    ),
                    rect(
                        x=num(x),
                        y=num(y + h * 0.38),
                        width=w,
                        height="4",
                        fill=paper,
                        opacity=".5",
                    ),
                    class_="gy",
                    style=delay(0.9),
                )
            )

        return "".join(presents)

    def ground(self) -> str:
        fill, opacity = GROUND[self.palette.dark]
        outline = smooth(list(DRIFT)) + f"L{CANVAS.width} {CANVAS.height}L0 {CANVAS.height}Z"
        return path(d=outline, fill=fill, opacity=opacity)

    def topper(self, edges: list[Edge]) -> str:
        top_y = edges[-1][2] - self.tier / 2 - 20
        gold = self.accent(3)

        halo = circle(
            class_="gl",
            cx=num(self.cx),
            cy=num(top_y),
            r="34",
            fill="url(#halo)",
        )

        return halo + path(class_="st", d=star((self.cx, top_y), 17, 7), fill=gold)

    def draw(self) -> Drawing:
        tiers, edges = self.tiers()
        swags, bulbs = self.swags(edges)
        baubles = self.baubles(edges)
        lights = self.lights(bulbs)
        snow = Snowfall(self.scene).draw()

        body = (
            glow("halo", self.accent(3), stops=("0", ".55")),
            self.gridlines((820, 1180), (92, 140, 188, 236)),
            self.ground(),
            self.trunk(),
            tiers,
            self.presents(),
            swags,
            baubles,
            lights,
            self.topper(edges),
            self.baseline((820, 1180), self.floor, 9),
        )

        return Drawing(css=snow.css + self.css, body="".join(body), back=snow.body)
