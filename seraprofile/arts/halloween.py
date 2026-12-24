from __future__ import annotations

from dataclasses import dataclass

from ..common import records
from ..styles import Motion, flame
from ..svg import circle, delay, glow, group, lag, line, num, path, rect, tag
from .base import Art, Drawing, register
from .shapes import SHAPES

LEVELS = (214, 190, 198, 176, 186, 160, 170, 148, 156, 134, 142)

CRATERS = ((1136, 74, 8, ".18"), (1166, 100, 11, ".15"), (1160, 66, 5, ".18"))


@dataclass(frozen=True, slots=True)
class Bat:
    y: int
    scale: float
    start: float


BATS = records(
    Bat,
    (70, 1.0, 0.0),
    (120, 0.7, -5.0),
    (48, 0.55, -10.0),
)


@register("halloween")
class Candlesticks(Art):
    motions = (
        flame(".9s"),
        Motion(
            "bt",
            "16s linear infinite",
            {
                "from": {"transform": "translate(-120px,30px)"},
                "50%": {"transform": "translate(260px,-20px)"},
                "to": {"transform": "translate(640px,25px)"},
            },
        ),
        Motion(
            "wg",
            ".35s ease-in-out infinite alternate",
            {"to": {"transform": "scaleY(.3)"}},
            pivot="center",
        ),
    )

    def moon(self) -> str:
        color = self.accent(3)

        craters = "".join(
            circle(
                cx=x,
                cy=y,
                r=r,
                fill=self.palette.bg,
                opacity=opacity,
            )
            for x, y, r, opacity in CRATERS
        )

        return (
            glow("mg", color, stops=(".55", ".35"))
            + circle(
                cx="1150",
                cy="86",
                r="86",
                fill="url(#mg)",
            )
            + circle(
                cx="1150",
                cy="86",
                r="48",
                fill=color,
            )
            + craters
        )

    def flames(self, x: int, high: float) -> str:
        outer = path(
            class_="fm",
            d=f"M{x + 11} {num(high - 2)}{SHAPES['flame']}",
            fill=self.accent(3),
            style=lag(self.rng.uniform(0, 1), digits=2),
        )

        inner = path(
            class_="fm",
            d=f"M{x + 11} {num(high - 3)}{SHAPES['ember']}",
            fill=self.accent(0),
            style=lag(self.rng.uniform(0, 1), digits=2),
        )

        return outer + inner

    def candle(self, index: int) -> str:
        x = 720 + index * 42
        open_, close = float(LEVELS[index]), float(LEVELS[index + 1])
        high = min(open_, close) - self.rng.uniform(8, 20)
        low = max(open_, close) + self.rng.uniform(8, 18)
        rising = close < open_
        top, bottom = min(open_, close), max(open_, close)

        wick = line(
            x1=x + 11,
            y1=num(high),
            x2=x + 11,
            y2=num(low),
            stroke=self.palette.muted,
            stroke_width="1.6",
        )

        body = rect(
            x=x,
            y=num(top),
            width="22",
            height=num(max(bottom - top, 4)),
            rx="2",
            fill=self.accent(0 if rising else 1),
        )

        candle = group(
            wick,
            body,
            class_="gy",
            style=delay(0.06 * index),
        )

        if not rising:
            return candle

        return candle + self.flames(x, high)

    def bat(self, bat: Bat) -> str:
        ink = self.palette.ink

        wings = path(
            class_="wg",
            d=SHAPES["wings"],
            fill=ink,
            opacity=".85",
        )

        torso = tag(
            "ellipse",
            cx="0",
            cy="0",
            rx="4",
            ry="6",
            fill=ink,
        )
        pose = group(wings, torso, transform=f"translate(700 {bat.y}) scale({bat.scale})")

        return group(pose, class_="bt", style=delay(bat.start, digits=1))

    def draw(self) -> Drawing:
        candles = "".join(self.candle(index) for index in range(len(LEVELS) - 1))

        body = (
            self.moon(),
            self.gridlines((706, 1150), (120, 170, 220)),
            candles,
            self.baseline((706, 1150), 276, 10),
            "".join(self.bat(bat) for bat in BATS),
        )

        return Drawing(css=self.css, body="".join(body))
