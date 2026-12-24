from __future__ import annotations

from collections.abc import Iterable, Mapping
from functools import partial
from itertools import pairwise, starmap

Point = tuple[float, float]


def num(value: float) -> str:
    shown = f"{value:.1f}"
    return shown[:-2] if shown.endswith(".0") else shown


def attribute_name(name: str) -> str:
    return name.rstrip("_").replace("_", "-")


def attribute(name: str, value: object) -> str:
    return f' {attribute_name(name)}="{value}"'


def attributes(values: Mapping[str, object]) -> str:
    present = ((name, value) for name, value in values.items() if value is not None)
    return "".join(starmap(attribute, present))


def tag(name: str, /, *children: str, **attrs: object) -> str:
    opening = f"<{name}{attributes(attrs)}"

    if not children:
        return f"{opening}/>"

    return f"{opening}>{''.join(children)}</{name}>"


circle = partial(tag, "circle")
rect = partial(tag, "rect")
line = partial(tag, "line")
path = partial(tag, "path")
group = partial(tag, "g")
text = partial(tag, "text")
defs = partial(tag, "defs")


def delay(seconds: float, digits: int = 2) -> str:
    return f"animation-delay:{seconds:.{digits}f}s"


def lag(seconds: float, digits: int = 1) -> str:
    return f"animation-delay:-{seconds:.{digits}f}s"


def points(pairs: Iterable[Point]) -> str:
    return " ".join(f"{num(x)},{num(y)}" for x, y in pairs)


def polygon(pairs: Iterable[Point]) -> str:
    corners = " L".join(f"{num(x)} {num(y)}" for x, y in pairs)
    return f"M{corners}Z"


def smooth(pairs: list[Point]) -> str:
    start_x, start_y = pairs[0]
    steps = [f"M{num(start_x)} {num(start_y)}"]

    for (x0, y0), (x1, y1) in pairwise(pairs):
        middle = num((x0 + x1) / 2)
        steps.append(f"C{middle} {num(y0)} {middle} {num(y1)} {num(x1)} {num(y1)}")

    return "".join(steps)


def stop(offset: str, color: str, opacity: str | None = None) -> str:
    return tag(
        "stop",
        offset=offset,
        stop_color=color,
        stop_opacity=opacity,
    )


def fade(identifier: str, color: str, *, strength: str) -> str:
    gradient = tag(
        "linearGradient",
        stop("0", color, strength),
        stop("1", color, "0"),
        id=identifier,
        x1="0",
        y1="0",
        x2="0",
        y2="1",
    )

    return defs(gradient)


def glow(identifier: str, color: str, *, stops: tuple[str, str]) -> str:
    offset, strength = stops

    gradient = tag(
        "radialGradient",
        stop(offset, color, strength),
        stop("1", color, "0"),
        id=identifier,
    )

    return defs(gradient)
