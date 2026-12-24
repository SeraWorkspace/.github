from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import ClassVar

from ..common import Inventory
from ..styles import Motion, stylesheet
from ..svg import group, line, num
from ..theme import Palette

Box = tuple[float, float, float, float]
Span = tuple[float, float]
Sprite = Callable[[float, float, int], str]


@dataclass(frozen=True, slots=True)
class Scene:
    palette: Palette
    values: Mapping[str, str]
    commits: tuple[int, ...]
    rng: random.Random


@dataclass(frozen=True, slots=True)
class Drawing:
    css: str = ""
    body: str = ""
    back: str = ""


class Art(ABC):
    motions: ClassVar[tuple[Motion, ...]] = ()

    def __init__(self, scene: Scene) -> None:
        self.scene = scene
        self.palette = scene.palette
        self.rng = scene.rng

    @property
    def css(self) -> str:
        return stylesheet(*self.motions)

    def accent(self, index: int) -> str:
        return self.palette.accent(index)

    def scatter(self, count: int, box: Box, sprite: Sprite) -> str:
        x0, y0, x1, y1 = box

        return "".join(
            sprite(self.rng.uniform(x0, x1), self.rng.uniform(y0, y1), index)
            for index in range(count)
        )

    def gridlines(self, span: Span, ys: Iterable[float]) -> str:
        x0, x1 = span

        rules = (
            line(
                x1=num(x0),
                y1=num(y),
                x2=num(x1),
                y2=num(y),
            )
            for y in ys
        )

        return group(
            *rules,
            stroke=self.palette.grid,
            stroke_width="1",
            stroke_dasharray="2 5",
        )

    def baseline(self, span: Span, y: float, ticks: int) -> str:
        x0, x1 = span
        step = (x1 - x0) / ticks

        marks = "".join(
            line(
                x1=num(x0 + step * index),
                y1=num(y),
                x2=num(x0 + step * index),
                y2=num(y + 5),
            )
            for index in range(ticks + 1)
        )

        return group(
            line(
                x1=num(x0),
                y1=num(y),
                x2=num(x1),
                y2=num(y),
            ),
            marks,
            stroke=self.palette.muted,
            stroke_width="1",
            opacity=".55",
        )

    @abstractmethod
    def draw(self) -> Drawing: ...


ARTS: Inventory[type[Art]] = Inventory()

register = ARTS.register


def paint(art: str, scene: Scene) -> Drawing:
    return ARTS[art](scene).draw()
