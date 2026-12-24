from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from functools import partial
from typing import ClassVar

from ..common import records
from ..styles import Motion, falling
from ..svg import circle, group, lag, num, rect
from ..theme import CANVAS
from .base import Art, Drawing, Scene, Sprite

SNOW_COLORS = {True: "#ffffff", False: "#9fb3c8"}


@dataclass(frozen=True, slots=True)
class Flurry:
    count: int
    radius: float
    speed: float
    opacity: float


FLURRIES = records(
    Flurry,
    (46, 1.3, 22.0, 0.55),
    (30, 2.0, 15.0, 0.75),
    (16, 2.8, 10.0, 0.9),
)


class Falling(Art):
    def __init__(
        self,
        scene: Scene,
        *,
        name: str,
        count: int,
        speed: float,
        sprite: Sprite,
        x_from: float = 0,
    ) -> None:
        super().__init__(scene)
        self.name = name
        self.count = count
        self.speed = speed
        self.sprite = sprite
        self.x_from = x_from

    def draw(self) -> Drawing:
        box = (self.x_from, 0, CANVAS.width, CANVAS.height)
        tile = self.scatter(self.count, box, self.sprite)

        body = group(
            group(tile),
            group(tile, transform=f"translate(0 -{CANVAS.height})"),
            class_=self.name,
        )

        return Drawing(css=falling(self.name, self.speed).css(), body=body)


class Snowfall(Art):
    motions = (
        Motion(
            "sw",
            "4s ease-in-out infinite alternate",
            {
                "from": {"transform": "translateX(-7px)"},
                "to": {"transform": "translateX(7px)"},
            },
            pivot="box",
        ),
    )

    def flake(self, x: float, y: float, index: int, *, radius: float) -> str:
        size = radius * self.rng.uniform(0.75, 1.2)

        return circle(
            class_="sw",
            cx=num(x),
            cy=num(y),
            r=num(size),
            style=lag(self.rng.uniform(0, 4)),
        )

    def draw(self) -> Drawing:
        color = SNOW_COLORS[self.palette.dark]
        css = [self.css]
        body = []

        for index, flurry in enumerate(FLURRIES):
            layer = Falling(
                self.scene,
                name=f"s{index}",
                count=flurry.count,
                speed=flurry.speed,
                sprite=partial(self.flake, radius=flurry.radius),
            ).draw()

            css.append(layer.css)
            body.append(group(layer.body, fill=color, opacity=flurry.opacity))

        return Drawing(css="".join(css), body="".join(body))


class Confetti(Art):
    motions = (
        Motion(
            "cf",
            "3s linear infinite",
            {"to": {"transform": "rotate(360deg)"}},
            pivot="center",
        ),
    )

    def __init__(self, scene: Scene, *, count: int = 34) -> None:
        super().__init__(scene)
        self.count = count

    def piece(self, x: float, y: float, index: int) -> str:
        color = self.accent(index)
        spin = lag(self.rng.uniform(0, 4))

        if index % 3 == 0:
            return circle(
                class_="cf",
                cx=num(x),
                cy=num(y),
                r="2.6",
                fill=color,
                style=spin,
            )

        upright = index % 2 == 1

        return rect(
            class_="cf",
            x=num(x),
            y=num(y),
            width=3 if upright else 7,
            height=7 if upright else 3,
            rx="1",
            fill=color,
            style=spin,
        )

    def draw(self) -> Drawing:
        layer = Falling(
            self.scene,
            name="cfl",
            count=self.count,
            speed=14.0,
            sprite=self.piece,
            x_from=640,
        ).draw()

        return Drawing(
            css=self.css + layer.css,
            body=group(layer.body, opacity=".8"),
        )


class Celebration(Art):
    confetti: ClassVar[int] = 34

    @abstractmethod
    def front(self) -> Drawing: ...

    def draw(self) -> Drawing:
        front = self.front()
        party = Confetti(self.scene, count=self.confetti).draw()

        return Drawing(
            css=front.css + party.css,
            body=front.body,
            back=party.body,
        )
