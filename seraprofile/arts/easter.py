from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from ..common import records
from ..styles import Motion
from ..svg import circle, group, lag, line, num, path, points, rect, tag
from ..theme import CANVAS
from .base import Art, Drawing, register
from .shapes import egg

STRIPES = (14, 22, 30, 26, 38, 30, 20, 12)


@dataclass(frozen=True, slots=True)
class Egg:
    cx: int
    width: int
    height: int
    accent: int
    pattern: str

    @property
    def cy(self) -> float:
        return 270 - self.height / 2

    @property
    def left(self) -> float:
        return self.cx - self.width / 2

    @property
    def top(self) -> float:
        return self.cy - self.height / 2


EGGS = records(
    Egg,
    (820, 96, 124, 1, "zigzag"),
    (960, 112, 146, 2, "bars"),
    (1100, 92, 118, 3, "speckles"),
)


@register("easter")
class Eggs(Art):
    motions = (
        Motion(
            "eg",
            "3.4s ease-in-out infinite",
            {
                "0%,100%": {"transform": "rotate(-3deg)"},
                "50%": {"transform": "rotate(3deg)"},
            },
            pivot="bottom",
        ),
        Motion(
            "gr",
            "2.8s ease-in-out infinite alternate",
            {"to": {"transform": "skewX(6deg)"}},
            pivot="bottom",
        ),
    )

    @property
    def patterns(self) -> Mapping[str, Callable[[Egg], str]]:
        return {
            "zigzag": self.zigzag,
            "bars": self.bars,
            "speckles": self.speckles,
        }

    def zigzag(self, shell: Egg) -> str:
        bands = []

        for band in range(3):
            y = shell.top + 30 + band * 32
            flip = 1 if band % 2 else -1

            pairs = [
                (shell.left + k * shell.width / 10, y + (8 if k % 2 else -8) * flip)
                for k in range(11)
            ]

            bands.append(
                tag(
                    "polyline",
                    points=points(pairs),
                    fill="none",
                    stroke=self.palette.bg,
                    stroke_width="3.2",
                    stroke_linejoin="round",
                )
            )

        return "".join(bands)

    def bars(self, shell: Egg) -> str:
        paint = self.palette.bg
        left, cy = shell.left, shell.cy

        columns = "".join(
            rect(
                x=num(left + 8 + k * 12),
                y=num(cy + 22 - v),
                width="8",
                height=num(v),
                rx="1.5",
                fill=paint,
                opacity=".85",
            )
            for k, v in enumerate(STRIPES)
        )

        axis = line(
            x1=num(left),
            y1=num(cy + 24),
            x2=num(left + shell.width),
            y2=num(cy + 24),
            stroke=paint,
            stroke_width="2",
        )

        band = rect(
            x=num(left),
            y=num(shell.top + 22),
            width=shell.width,
            height="6",
            fill=paint,
            opacity=".6",
        )

        return columns + axis + band

    def speckles(self, shell: Egg) -> str:
        left, top = shell.left, shell.top

        return "".join(
            circle(
                cx=num(self.rng.uniform(left + 8, left + shell.width - 8)),
                cy=num(self.rng.uniform(top + 14, top + shell.height - 10)),
                r=num(self.rng.uniform(2.5, 5.5)),
                fill=self.palette.bg,
                opacity=".85",
            )
            for _ in range(18)
        )

    def decorated(self, shell: Egg, index: int) -> str:
        outline = egg((shell.cx, shell.cy), (shell.width, shell.height))
        clip = f"egg{index}"
        pattern = self.patterns[shell.pattern](shell)

        mask = tag("clipPath", path(d=outline), id=clip)

        body = group(
            path(d=outline, fill=self.accent(shell.accent)),
            group(pattern, clip_path=f"url(#{clip})"),
            class_="eg",
            style=lag(index * 1.1),
        )

        return mask + body

    def grass(self) -> str:
        blades = []
        x = 690.0

        while x < CANVAS.width - 10:
            height = self.rng.uniform(10, 34)

            blades.append(
                rect(
                    class_="gr",
                    x=num(x),
                    y=num(282 - height),
                    width="4",
                    height=num(height),
                    rx="2",
                    fill=self.accent(0),
                    opacity=f"{self.rng.uniform(.45, .9):.2f}",
                    style=lag(self.rng.uniform(0, 3)),
                )
            )

            x += self.rng.uniform(5, 9)

        return "".join(blades)

    def draw(self) -> Drawing:
        eggs = "".join(self.decorated(shell, index) for index, shell in enumerate(EGGS))

        body = (
            self.gridlines((700, 1220), (90, 140, 190)),
            eggs,
            self.grass(),
            self.baseline((690, 1260), 284, 14),
        )

        return Drawing(css=self.css, body="".join(body))
