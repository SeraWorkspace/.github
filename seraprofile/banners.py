from __future__ import annotations

import random
from collections.abc import Mapping
from dataclasses import dataclass
from html import escape

from .arts import Drawing, Scene, paint
from .styles import BASE_CSS
from .svg import circle, defs, group, num, rect, stop, tag, text
from .theme import CANVAS, FONTS, Palette


@dataclass(frozen=True, slots=True)
class Fit:
    size: float
    width: float
    factor: float

    def __call__(self, caption: str) -> float:
        return min(self.size, self.width / max(len(caption) * self.factor, 1))


FITS = {
    "title": Fit(size=58, width=600, factor=0.56),
    "subtitle": Fit(size=20, width=600, factor=0.5),
}


def backdrop(palette: Palette) -> str:
    gradient = tag(
        "linearGradient",
        stop("0", palette.bg),
        stop("1", palette.bg2),
        id="bg",
        x1="0",
        y1="0",
        x2="1",
        y2="1",
    )

    texture = tag(
        "pattern",
        circle(
            cx="2",
            cy="2",
            r="1",
            fill=palette.grid,
        ),
        id="dots",
        width="24",
        height="24",
        patternUnits="userSpaceOnUse",
    )

    frame = tag(
        "clipPath",
        rect(width=CANVAS.width, height=CANVAS.height, rx="20"),
        id="frame",
    )

    return defs(gradient, texture, frame)


def headline(palette: Palette, *, eyebrow: str, title: str, subtitle: str) -> str:
    title_size = FITS["title"](title)
    subtitle_size = FITS["subtitle"](subtitle)
    title_y = 150 + title_size * 0.62

    rule = rect(
        x="72",
        y="98",
        width="28",
        height="3",
        rx="1.5",
        fill=palette.accent(1),
    )

    kicker = text(
        escape(eyebrow.upper()),
        x="110",
        y="104",
        font_family=FONTS["sans"],
        font_size="13",
        font_weight="600",
        letter_spacing="2.4",
        fill=palette.muted,
    )

    heading = text(
        escape(title),
        x="70",
        y=num(title_y),
        font_family=FONTS["serif"],
        font_size=num(title_size),
        font_weight="700",
        fill=palette.ink,
    )

    tagline = text(
        escape(subtitle),
        x="72",
        y=num(title_y + 42),
        font_family=FONTS["sans"],
        font_size=num(subtitle_size),
        fill=palette.muted,
    )

    return group(
        rule,
        kicker,
        heading,
        tagline,
        class_="fd",
    )


def canvas(drawing: Drawing, caption: str) -> str:
    fill = rect(width=CANVAS.width, height=CANVAS.height, fill="url(#bg)")

    dots = rect(
        width=CANVAS.width,
        height=CANVAS.height,
        fill="url(#dots)",
        opacity=".7",
    )

    return group(
        fill,
        dots,
        drawing.back,
        drawing.body,
        caption,
        clip_path="url(#frame)",
    )


def border(palette: Palette) -> str:
    return rect(
        x=".5",
        y=".5",
        width=CANVAS.width - 1,
        height=CANVAS.height - 1,
        rx="19.5",
        fill="none",
        stroke=palette.grid,
    )


def render_banner(
    *,
    art: str,
    palette: Palette,
    eyebrow: str,
    title: str,
    subtitle: str,
    values: Mapping[str, str],
    commits: tuple[int, ...] = (),
    seed: int = 7,
) -> str:
    scene = Scene(
        palette=palette,
        values=values,
        commits=commits,
        rng=random.Random(f"{art}:{seed}"),
    )

    drawing = paint(art, scene)
    label = escape(f"{title}. {subtitle}")

    caption = headline(
        palette,
        eyebrow=eyebrow,
        title=title,
        subtitle=subtitle,
    )

    svg = tag(
        "svg",
        tag("title", label),
        tag("style", BASE_CSS + drawing.css),
        backdrop(palette),
        canvas(drawing, caption),
        border(palette),
        xmlns="http://www.w3.org/2000/svg",
        viewBox=f"0 0 {CANVAS.width} {CANVAS.height}",
        width=CANVAS.width,
        height=CANVAS.height,
        role="img",
        aria_label=label,
    )

    return svg + "\n"
