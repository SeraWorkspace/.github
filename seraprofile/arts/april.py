from __future__ import annotations

import math

from ..styles import Motion
from ..svg import delay, group, num, path, rect, text
from ..theme import FONTS
from .base import Art, Drawing, register
from .shapes import wedge

SLICES = ((0, 214, 0), (214, 300, 1), (300, 360, 2))

BARS = (62, 98, 74, 120, 86)

LEGEND = (
    ("Pie charts", 0),
    ("Also pie charts", 1),
    ("Bars, in denial", 2),
)


@register("april-fools")
class PieEverything(Art):
    cx = 1170.0
    cy = 160.0
    radius = 74.0

    motions = (
        Motion(
            "ex",
            "4s cubic-bezier(.5,0,.3,1) infinite",
            {
                "0%,55%,100%": {"transform": "translate(0,0)"},
                "65%,90%": {"transform": "translate(var(--dx),var(--dy))"},
            },
        ),
        Motion(
            "tp",
            "5s cubic-bezier(.6,0,.3,1.4) 1s infinite",
            {
                "0%,40%": {"transform": "rotate(0)"},
                "55%,85%": {"transform": "rotate(90deg)"},
                "100%": {"transform": "rotate(0)"},
            },
            pivot="bottom",
        ),
        Motion(
            "pi",
            "18s linear infinite",
            {"to": {"transform": "rotate(360deg)"}},
            pivot="center",
        ),
    )

    def pie(self) -> str:
        slices = []

        for index, (start, end, accent) in enumerate(SLICES):
            middle = math.radians((start + end) / 2 - 90)
            nudge = f"--dx:{num(14 * math.cos(middle))}px;--dy:{num(14 * math.sin(middle))}px"

            slices.append(
                path(
                    class_="ex" if index == 2 else "",
                    d=wedge((self.cx, self.cy), self.radius, (start, end)),
                    fill=self.accent(accent),
                    stroke=self.palette.bg,
                    stroke_width="3",
                    style=nudge,
                )
            )

        return group(*slices, class_="pi")

    def bars(self) -> str:
        return "".join(
            rect(
                class_="tp" if index == 4 else "gy",
                x=704 + index * 44,
                y=270 - value,
                width="30",
                height=value,
                rx="3",
                fill=self.accent(index % 2 * 3),
                opacity=".8",
                style=delay(0.1 * index),
            )
            for index, value in enumerate(BARS)
        )

    def legend(self) -> str:
        entries = []

        for index, (label, accent) in enumerate(LEGEND):
            y = 118 + index * 26

            swatch = rect(
                x="960",
                y=y - 10,
                width="12",
                height="12",
                rx="2",
                fill=self.accent(accent),
            )

            caption = text(
                label,
                x="980",
                y=y,
                font_family=FONTS["sans"],
                font_size="13",
                fill=self.palette.muted,
            )

            entries.append(swatch + caption)

        return "".join(entries)

    def draw(self) -> Drawing:
        body = (
            self.gridlines((704, 940), (130, 170, 210, 250)),
            self.bars(),
            self.baseline((704, 940), 276, 5),
            self.pie(),
            self.legend(),
        )

        return Drawing(css=self.css, body="".join(body))
