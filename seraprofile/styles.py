from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from itertools import starmap

from .theme import CANVAS

Declarations = Mapping[str, str]

PIVOTS: Mapping[str, Declarations] = {
    "none": {},
    "box": {"transform-box": "fill-box"},
    "center": {"transform-box": "fill-box", "transform-origin": "50% 50%"},
    "bottom": {"transform-box": "fill-box", "transform-origin": "50% 100%"},
}

EASINGS = {
    "grow": "cubic-bezier(.2,.8,.2,1)",
    "draw": "cubic-bezier(.4,0,.2,1)",
}

GROW = f"1.1s {EASINGS['grow']} both"

FLAME_FRAMES: Mapping[str, Declarations] = {
    "0%": {"transform": "scale(1,1) skewX(0)"},
    "50%": {"transform": "scale(.9,1.12) skewX(4deg)"},
    "100%": {"transform": "scale(1.05,.94) skewX(-3deg)"},
}


def declarations(values: Declarations) -> str:
    return ";".join(f"{name}:{value}" for name, value in values.items())


def block(selector: str, content: str) -> str:
    return f"{selector}{{{content}}}"


def ruleset(selector: str, values: Declarations) -> str:
    return block(selector, declarations(values))


@dataclass(frozen=True, slots=True)
class Motion:
    name: str
    timing: str
    frames: Mapping[str, Declarations]
    pivot: str = "none"
    lead: Declarations = field(default_factory=dict)
    layers: tuple[str, ...] = ()

    @property
    def animation(self) -> str:
        return ",".join((*self.layers, f"{self.name} {self.timing}"))

    @property
    def style(self) -> Declarations:
        return {
            **PIVOTS[self.pivot],
            **self.lead,
            "animation": self.animation,
        }

    def css(self) -> str:
        frames = "".join(starmap(ruleset, self.frames.items()))
        rule = ruleset(f".{self.name}", self.style)

        return rule + block(f"@keyframes {self.name}", frames)


def stylesheet(*motions: Motion) -> str:
    return "".join(motion.css() for motion in motions)


def falling(name: str, speed: float) -> Motion:
    return Motion(
        name,
        f"{speed:.1f}s linear infinite",
        {
            "from": {"transform": "translateY(0)"},
            "to": {"transform": f"translateY({CANVAS.height}px)"},
        },
    )


def flame(duration: str) -> Motion:
    return Motion(
        "fm",
        f"{duration} ease-in-out infinite alternate",
        FLAME_FRAMES,
        pivot="bottom",
    )


REDUCED_MOTION = block(
    "@media (prefers-reduced-motion:reduce)",
    ruleset("*", {"animation": "none!important"}),
)

BASE_MOTIONS = (
    Motion(
        "gx",
        GROW,
        {"from": {"transform": "scaleX(0)"}},
        pivot="center",
    ),
    Motion(
        "gy",
        GROW,
        {"from": {"transform": "scaleY(0)"}},
        pivot="bottom",
    ),
    Motion(
        "dr",
        f"2.6s {EASINGS['draw']} both",
        {"from": {"stroke-dashoffset": "1"}},
        lead={"stroke-dasharray": "1"},
    ),
    Motion("fd", "1.2s ease both", {"from": {"opacity": "0"}}),
    Motion(
        "tw",
        "2.8s ease-in-out infinite",
        {"0%,100%": {"opacity": "1"}, "50%": {"opacity": ".2"}},
    ),
    Motion(
        "pl",
        "2.4s ease-out infinite",
        {
            "from": {"transform": "scale(.6)", "opacity": ".9"},
            "to": {"transform": "scale(2.6)", "opacity": "0"},
        },
        pivot="center",
    ),
)

BASE_CSS = stylesheet(*BASE_MOTIONS) + REDUCED_MOTION
