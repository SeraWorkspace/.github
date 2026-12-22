from __future__ import annotations

import math
import random
from dataclasses import dataclass
from html import escape
from typing import Callable

WIDTH = 1280
HEIGHT = 320
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Arial,sans-serif"
SERIF = "Georgia,'Iowan Old Style','Times New Roman',serif"

BASE_CSS = (
    ".gx{transform-box:fill-box;transform-origin:50% 50%;animation:gx 1.1s cubic-bezier(.2,.8,.2,1) both}"
    "@keyframes gx{from{transform:scaleX(0)}}"
    ".gy{transform-box:fill-box;transform-origin:50% 100%;animation:gy 1.1s cubic-bezier(.2,.8,.2,1) both}"
    "@keyframes gy{from{transform:scaleY(0)}}"
    ".dr{stroke-dasharray:1;animation:dr 2.6s cubic-bezier(.4,0,.2,1) both}"
    "@keyframes dr{from{stroke-dashoffset:1}}"
    ".fd{animation:fd 1.2s ease both}"
    "@keyframes fd{from{opacity:0}}"
    ".tw{animation:tw 2.8s ease-in-out infinite}"
    "@keyframes tw{0%,100%{opacity:1}50%{opacity:.2}}"
    ".pl{transform-box:fill-box;transform-origin:50% 50%;animation:pl 2.4s ease-out infinite}"
    "@keyframes pl{from{transform:scale(.6);opacity:.9}to{transform:scale(2.6);opacity:0}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


@dataclass(frozen=True)
class Palette:
    bg: str
    bg2: str
    ink: str
    muted: str
    grid: str
    accents: tuple[str, ...]
    dark: bool

    @staticmethod
    def from_dict(data: dict[str, object], dark: bool) -> Palette:
        accents = data["accents"]
        assert isinstance(accents, list)
        return Palette(str(data["bg"]), str(data["bg2"]), str(data["ink"]), str(data["muted"]), str(data["grid"]), tuple(str(item) for item in accents), dark)

    def accent(self, index: int) -> str:
        return self.accents[index % len(self.accents)]


@dataclass(frozen=True)
class Art:
    css: str
    body: str
    back: str = ""


@dataclass(frozen=True)
class Scene:
    palette: Palette
    values: dict[str, str]
    commits: tuple[int, ...]
    rng: random.Random


def num(value: float) -> str:
    text = f"{value:.1f}"
    return text[:-2] if text.endswith(".0") else text


def points(pairs: list[tuple[float, float]]) -> str:
    return " ".join(f"{num(x)},{num(y)}" for x, y in pairs)


def smooth(pairs: list[tuple[float, float]]) -> str:
    path = f"M{num(pairs[0][0])} {num(pairs[0][1])}"
    for index in range(1, len(pairs)):
        x0, y0 = pairs[index - 1]
        x1, y1 = pairs[index]
        mid = (x0 + x1) / 2
        path += f"C{num(mid)} {num(y0)} {num(mid)} {num(y1)} {num(x1)} {num(y1)}"
    return path


def delay(seconds: float) -> str:
    return f'style="animation-delay:{seconds:.2f}s"'


def fit(text: str, size: float, width: float, factor: float) -> float:
    return min(size, width / max(len(text) * factor, 1))


def star(cx: float, cy: float, outer: float, inner: float, tips: int = 5) -> str:
    pairs = []
    for index in range(tips * 2):
        radius = outer if index % 2 == 0 else inner
        angle = -math.pi / 2 + index * math.pi / tips
        pairs.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return "M" + " L".join(f"{num(x)} {num(y)}" for x, y in pairs) + "Z"


def particles(rng: random.Random, count: int, box: tuple[float, float, float, float], draw: Callable[[float, float, int], str]) -> str:
    x0, y0, x1, y1 = box
    return "".join(draw(rng.uniform(x0, x1), rng.uniform(y0, y1), index) for index in range(count))


def falling_layer(scene: Scene, name: str, count: int, speed: float, draw: Callable[[float, float, int], str], x_from: float = 0) -> tuple[str, str]:
    tile = particles(scene.rng, count, (x_from, 0, WIDTH, HEIGHT), draw)
    css = (
        f".{name}{{animation:{name} {speed:.1f}s linear infinite}}"
        f"@keyframes {name}{{from{{transform:translateY(0)}}to{{transform:translateY({HEIGHT}px)}}}}"
    )
    body = f'<g class="{name}"><g>{tile}</g><g transform="translate(0 -{HEIGHT})">{tile}</g></g>'
    return css, body


def snow(scene: Scene) -> tuple[str, str]:
    color = "#ffffff" if scene.palette.dark else "#9fb3c8"
    css = (
        ".sw{transform-box:fill-box;animation:sw 4s ease-in-out infinite alternate}"
        "@keyframes sw{from{transform:translateX(-7px)}to{transform:translateX(7px)}}"
    )
    body = ""
    for index, (count, radius, speed, opacity) in enumerate(((46, 1.3, 22.0, 0.55), (30, 2.0, 15.0, 0.75), (16, 2.8, 10.0, 0.9))):
        def flake(x: float, y: float, item: int, radius: float = radius) -> str:
            size = radius * scene.rng.uniform(0.75, 1.2)
            return f'<circle class="sw" cx="{num(x)}" cy="{num(y)}" r="{num(size)}" style="animation-delay:-{scene.rng.uniform(0, 4):.1f}s"/>'
        layer_css, layer_body = falling_layer(scene, f"s{index}", count, speed, flake)
        css += layer_css
        body += f'<g fill="{color}" opacity="{opacity}">{layer_body}</g>'
    return css, body


def confetti(scene: Scene, count: int = 34) -> tuple[str, str]:
    css = (
        ".cf{transform-box:fill-box;transform-origin:50% 50%;animation:cf 3s linear infinite}"
        "@keyframes cf{to{transform:rotate(360deg)}}"
    )
    def piece(x: float, y: float, index: int) -> str:
        color = scene.palette.accent(index)
        angle = scene.rng.uniform(0, 4)
        if index % 3 == 0:
            return f'<circle class="cf" cx="{num(x)}" cy="{num(y)}" r="2.6" fill="{color}" style="animation-delay:-{angle:.1f}s"/>'
        return f'<rect class="cf" x="{num(x)}" y="{num(y)}" width="{3 if index % 2 else 7}" height="{7 if index % 2 else 3}" rx="1" fill="{color}" style="animation-delay:-{angle:.1f}s"/>'
    layer_css, layer_body = falling_layer(scene, "cfl", count, 14.0, piece, 640)
    return css + layer_css, f'<g opacity=".8">{layer_body}</g>'


def baseline(p: Palette, x0: float, x1: float, y: float, ticks: int) -> str:
    step = (x1 - x0) / ticks
    marks = "".join(f'<line x1="{num(x0 + step * index)}" y1="{num(y)}" x2="{num(x0 + step * index)}" y2="{num(y + 5)}"/>' for index in range(ticks + 1))
    return f'<g stroke="{p.muted}" stroke-width="1" opacity=".55"><line x1="{num(x0)}" y1="{num(y)}" x2="{num(x1)}" y2="{num(y)}"/>{marks}</g>'


def gridlines(p: Palette, x0: float, x1: float, ys: list[float]) -> str:
    lines = "".join(f'<line x1="{num(x0)}" y1="{num(y)}" x2="{num(x1)}" y2="{num(y)}"/>' for y in ys)
    return f'<g stroke="{p.grid}" stroke-width="1" stroke-dasharray="2 5">{lines}</g>'


def art_default(scene: Scene) -> Art:
    p = scene.palette
    values = [38, 52, 47, 66, 58, 74, 69, 88, 81, 97, 104, 122]
    x0, base, width, gap = 720.0, 266.0, 26.0, 14.0
    scale = 1.55
    bars = ""
    tops: list[tuple[float, float]] = []
    for index, value in enumerate(values):
        x = x0 + index * (width + gap)
        height = value * scale
        tops.append((x + width / 2, base - height - 18))
        color = p.accent(0) if index < len(values) - 1 else p.accent(1)
        bars += f'<rect class="gy br" x="{num(x)}" y="{num(base - height)}" width="{num(width)}" height="{num(height)}" rx="3" fill="{color}" opacity="{0.35 + 0.05 * index:.2f}" {delay(0.05 * index)}/>'
    line = smooth(tops)
    area = line + f"L{num(tops[-1][0])} {num(base)}L{num(tops[0][0])} {num(base)}Z"
    last = tops[-1]
    dots = "".join(f'<circle class="fd" cx="{num(x)}" cy="{num(y)}" r="3.2" fill="{p.bg}" stroke="{p.accent(2)}" stroke-width="2" {delay(1.4 + 0.08 * index)}/>' for index, (x, y) in enumerate(tops[:-1]))
    css = (
        ".br{animation:gy 1.1s cubic-bezier(.2,.8,.2,1) both,br 5s ease-in-out 1.4s infinite alternate}"
        "@keyframes br{to{transform:scaleY(.94)}}"
    )
    body = (
        gridlines(p, 700, 1220, [106, 146, 186, 226])
        + f'<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p.accent(2)}" stop-opacity=".22"/><stop offset="1" stop-color="{p.accent(2)}" stop-opacity="0"/></linearGradient></defs>'
        + bars
        + f'<path class="fd" d="{area}" fill="url(#ar)" {delay(1.2)}/>'
        + f'<path class="dr" pathLength="1" d="{line}" fill="none" stroke="{p.accent(2)}" stroke-width="2.6" stroke-linecap="round" {delay(0.5)}/>'
        + dots
        + f'<circle class="pl" cx="{num(last[0])}" cy="{num(last[1])}" r="6" fill="{p.accent(1)}" {delay(2.4)}/>'
        + f'<circle class="fd" cx="{num(last[0])}" cy="{num(last[1])}" r="5.5" fill="{p.accent(1)}" stroke="{p.bg}" stroke-width="2" {delay(2.2)}/>'
        + baseline(p, 706, 1214, 272, 12)
    )
    return Art(css, body)


def art_christmas(scene: Scene) -> Art:
    p = scene.palette
    cx, base = 1000.0, 262.0
    widths = [300, 262, 236, 198, 170, 134, 104, 70, 40]
    height, gap = 17.0, 5.0
    tiers = ""
    edges: list[tuple[float, float, float]] = []
    for index, width in enumerate(widths):
        y = base - (index + 1) * (height + gap)
        tiers += f'<rect class="gx" x="{num(cx - width / 2)}" y="{num(y)}" width="{width}" height="{num(height)}" rx="3" fill="{p.accent(index % 2)}" {delay(0.08 * index)}/>'
        edges.append((cx - width / 2, cx + width / 2, y + height / 2))
    swags = ""
    bulbs: list[tuple[float, float]] = []
    for order, index in enumerate(range(1, len(edges) - 1, 2)):
        left, right, y = edges[index]
        top = y - height / 2
        sag = height + 6
        swags += f'<path class="dr" pathLength="1" d="M{num(left + 6)} {num(top + 2)}Q{num(cx)} {num(top + sag * 2)} {num(right - 6)} {num(top + 2)}" fill="none" stroke="{p.accent(3)}" stroke-width="1.8" stroke-linecap="round" {delay(1.0 + 0.2 * order)}/>'
        for step in range(1, 6):
            t = step / 6
            bx = (1 - t) ** 2 * (left + 6) + 2 * (1 - t) * t * cx + t * t * (right - 6)
            by = (1 - t) ** 2 * (top + 2) + 2 * (1 - t) * t * (top + sag * 2) + t * t * (top + 2)
            bulbs.append((bx, by))
    ornaments = ""
    for index, (left, right, y) in enumerate(edges[:-1]):
        if index % 2 == 1:
            continue
        slots = max(1, int((right - left) / 64))
        for slot in range(slots):
            x = left + 16 + (slot + 0.5) * (right - left - 32) / slots + scene.rng.uniform(-6, 6)
            color = p.accent(2) if (index // 2 + slot) % 2 == 0 else p.accent(3)
            ornaments += f'<circle class="tw" cx="{num(x)}" cy="{num(y + 7)}" r="{5 if index < 4 else 4}" fill="{color}" stroke="{p.bg}" stroke-width="1.5" style="animation-delay:{1.6 + scene.rng.uniform(0, 2.8):.1f}s"/>'
    ornaments += "".join(f'<circle class="tw" cx="{num(x)}" cy="{num(y)}" r="2.4" fill="{p.accent(3)}" style="animation-delay:{2.0 + scene.rng.uniform(0, 2.4):.1f}s"/>' for x, y in bulbs)
    top_y = edges[-1][2] - height / 2 - 20
    floor = 284.0
    trunk = f'<rect class="gy" x="{num(cx - 14)}" y="{num(base - 4)}" width="28" height="{num(floor - base + 4)}" rx="2" fill="{p.muted}"/>'
    gifts = ""
    for x, w, h, color in ((cx - 156, 44, 28, p.accent(2)), (cx - 104, 32, 20, p.accent(3)), (cx + 70, 50, 24, p.accent(3)), (cx + 128, 30, 36, p.accent(2))):
        y = floor - h
        gifts += (
            f'<g class="gy" {delay(0.9)}><rect x="{num(x)}" y="{num(y)}" width="{w}" height="{h}" rx="2" fill="{color}"/>'
            f'<rect x="{num(x + w / 2 - 2.5)}" y="{num(y)}" width="5" height="{h}" fill="{p.bg}" opacity=".7"/>'
            f'<rect x="{num(x)}" y="{num(y + h * 0.38)}" width="{w}" height="4" fill="{p.bg}" opacity=".5"/></g>'
        )
    drift = [(0.0, 314.0), (260.0, 308.0), (520.0, 304.0), (720.0, 292.0), (840.0, 296.0), (960.0, 286.0), (1080.0, 284.0), (1180.0, 290.0), (1280.0, 284.0)]
    ground = smooth(drift) + f"L{WIDTH} {HEIGHT}L0 {HEIGHT}Z"
    snow_fill = "#e9eef2" if p.dark else "#ffffff"
    snow_css, snow_body = snow(scene)
    css = (
        snow_css
        + ".st{transform-box:fill-box;transform-origin:50% 50%;animation:st 3.2s ease-in-out infinite}"
        "@keyframes st{0%,100%{transform:scale(1) rotate(0)}50%{transform:scale(1.14) rotate(8deg)}}"
        ".gl{transform-box:fill-box;transform-origin:50% 50%;animation:gl 3.2s ease-in-out infinite}"
        "@keyframes gl{0%,100%{opacity:.35}50%{opacity:.8}}"
    )
    body = (
        f'<defs><radialGradient id="halo"><stop offset="0" stop-color="{p.accent(3)}" stop-opacity=".55"/><stop offset="1" stop-color="{p.accent(3)}" stop-opacity="0"/></radialGradient></defs>'
        + gridlines(p, 820, 1180, [92, 140, 188, 236])
        + f'<path d="{ground}" fill="{snow_fill}" opacity="{0.14 if p.dark else 0.9}"/>'
        + trunk
        + tiers
        + gifts
        + swags
        + ornaments
        + f'<circle class="gl" cx="{num(cx)}" cy="{num(top_y)}" r="34" fill="url(#halo)"/>'
        + f'<path class="st" d="{star(cx, top_y, 17, 7)}" fill="{p.accent(3)}"/>'
        + baseline(p, 820, 1180, floor, 9)
    )
    return Art(css, body, snow_body)


def art_new_year(scene: Scene) -> Art:
    p = scene.palette
    skyline = ""
    rng = scene.rng
    x = 660.0
    index = 0
    while x < WIDTH - 20:
        width = rng.choice((18, 22, 26, 30))
        height = rng.uniform(26, 96)
        skyline += f'<rect class="gy" x="{num(x)}" y="{num(292 - height)}" width="{width}" height="{num(height)}" rx="2" fill="{p.accent(0)}" opacity="{0.3 + (index % 3) * 0.12:.2f}" {delay(0.03 * index)}/>'
        for row in range(int(height // 16)):
            if rng.random() < 0.35:
                skyline += f'<rect class="tw" x="{num(x + width / 2 - 2)}" y="{num(292 - height + 8 + row * 16)}" width="4" height="5" fill="{p.accent(1)}" opacity=".8" style="animation-delay:{rng.uniform(0, 3):.1f}s"/>'
        x += width + 6
        index += 1
    bursts = ""
    css = (
        ".fw{transform-box:fill-box;transform-origin:50% 50%;animation:fw 3.6s cubic-bezier(.1,.7,.3,1) infinite both}"
        "@keyframes fw{0%,30%{transform:scale(.05);opacity:0}34%{opacity:1}80%{opacity:.85}100%{transform:scale(1);opacity:0}}"
        ".rk{animation:rk 3.6s cubic-bezier(.3,.6,.4,1) infinite both}"
        "@keyframes rk{0%{transform:translateY(var(--h));opacity:0}5%{opacity:1}30%{transform:translateY(0);opacity:1}33%,100%{opacity:0}}"
    )
    for count, (bx, by, radius, color, start) in enumerate(((820, 104, 62, p.accent(1), 0.0), (1010, 88, 66, p.accent(2), 1.2), (1170, 128, 52, p.accent(3), 2.3), (930, 168, 40, p.accent(1), 2.9))):
        rays = ""
        for ray in range(18):
            angle = ray * math.tau / 18
            length = radius * (0.7 + 0.3 * ((ray * 7 + count * 3) % 5) / 4)
            inner = radius * 0.22
            rays += f'<line x1="{num(bx + inner * math.cos(angle))}" y1="{num(by + inner * math.sin(angle))}" x2="{num(bx + length * math.cos(angle))}" y2="{num(by + length * math.sin(angle))}"/>'
            if ray % 2 == 0:
                rays += f'<circle cx="{num(bx + (length + 7) * math.cos(angle))}" cy="{num(by + (length + 7) * math.sin(angle))}" r="2.2" stroke="none" fill="{color}"/>'
        rise = 292 - by
        bursts += (
            f'<line class="rk" opacity="0" x1="{bx}" y1="{by}" x2="{bx}" y2="{by + 22}" stroke="{color}" stroke-width="2" stroke-linecap="round" style="--h:{num(rise)}px;animation-delay:{start:.1f}s"/>'
            f'<g class="fw" stroke="{color}" stroke-width="2.4" stroke-linecap="round" {delay(start)}>{rays}<circle cx="{bx}" cy="{by}" r="{num(radius)}" fill="none" stroke="none"/></g>'
        )
    sparkle = particles(rng, 26, (640, 10, WIDTH, 200), lambda sx, sy, item: f'<circle class="tw" cx="{num(sx)}" cy="{num(sy)}" r="{1.2 if item % 3 else 1.8}" fill="{p.ink}" opacity=".5" style="animation-delay:{rng.uniform(0, 3):.1f}s"/>')
    body = sparkle + bursts + skyline + baseline(p, 660, 1260, 296, 15)
    return Art(css, body)


def art_lunar(scene: Scene) -> Art:
    p = scene.palette
    css = (
        ".ln{animation:ln 4.5s ease-in-out infinite alternate}"
        "@keyframes ln{from{transform:rotate(-3.5deg)}to{transform:rotate(3.5deg)}}"
        ".up{animation:up 7s linear infinite}"
        "@keyframes up{from{transform:translateY(40px);opacity:0}20%{opacity:.9}to{transform:translateY(-200px);opacity:0}}"
    )
    lanterns = ""
    for index, (x, drop, size) in enumerate(((760, 96, 0.8), (860, 160, 1.0), (970, 118, 1.15), (1080, 186, 0.95), (1180, 132, 0.85))):
        w, h = 58 * size, 70 * size
        top = drop
        body_color = p.accent(0) if index % 2 == 0 else p.accent(2)
        ribs = "".join(f'<path d="M{num(x + k * w * 0.18)} {num(top + 4)}Q{num(x + k * w * 0.34)} {num(top + h / 2)} {num(x + k * w * 0.18)} {num(top + h - 4)}" fill="none" stroke="{p.accent(1)}" stroke-width="1.2" opacity=".55"/>' for k in (-1, 0, 1))
        lanterns += (
            f'<g class="ln" style="transform-origin:{x}px 0px;animation-delay:-{index * 0.9:.1f}s">'
            f'<line x1="{x}" y1="0" x2="{x}" y2="{num(top - 6)}" stroke="{p.muted}" stroke-width="1.2"/>'
            f'<rect x="{num(x - w * 0.22)}" y="{num(top - 7)}" width="{num(w * 0.44)}" height="8" rx="2" fill="{p.accent(1)}"/>'
            f'<rect x="{num(x - w / 2)}" y="{num(top)}" width="{num(w)}" height="{num(h)}" rx="{num(w * 0.42)}" fill="{body_color}"/>'
            + ribs
            + f'<rect x="{num(x - w * 0.22)}" y="{num(top + h - 1)}" width="{num(w * 0.44)}" height="8" rx="2" fill="{p.accent(1)}"/>'
            f'<line x1="{x}" y1="{num(top + h + 7)}" x2="{x}" y2="{num(top + h + 32 * size)}" stroke="{p.accent(1)}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{num(top + h / 2)}" r="{num(w * 0.12)}" fill="{p.accent(3)}" opacity=".35"/>'
            "</g>"
        )
    sparks = particles(scene.rng, 18, (680, 230, 1260, 320), lambda sx, sy, item: f'<circle class="up" cx="{num(sx)}" cy="{num(sy)}" r="{1.6 if item % 2 else 2.4}" fill="{p.accent(1 if item % 2 else 3)}" style="animation-delay:-{scene.rng.uniform(0, 7):.1f}s"/>')
    axis = f'<line x1="700" y1="1.5" x2="1250" y2="1.5" stroke="{p.accent(1)}" stroke-width="3"/>'
    clouds = "".join(f'<path d="M{x} {y}q18 -22 36 0q18 -22 36 0" fill="none" stroke="{p.accent(1)}" stroke-width="2" opacity=".35"/>' for x, y in ((700, 280), (1140, 268), (900, 296)))
    return Art(css, axis + clouds + sparks + lanterns)


def art_valentines(scene: Scene) -> Art:
    p = scene.palette
    cx, cy, scale = 990.0, 156.0, 7.0
    samples = []
    for index in range(61):
        t = index / 60 * math.tau
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        samples.append((cx + x * scale, cy - y * scale))
    outline = "M" + " L".join(f"{num(x)} {num(y)}" for x, y in samples) + "Z"
    markers = "".join(f'<circle class="fd" cx="{num(x)}" cy="{num(y)}" r="2.6" fill="{p.accent(0)}" {delay(0.8 + index * 0.03)}/>' for index, (x, y) in enumerate(samples[:-1]) if index % 3 == 0)
    css = (
        ".hb{transform-box:fill-box;transform-origin:50% 50%;animation:hb 1.6s ease-in-out 3s infinite}"
        "@keyframes hb{0%,40%,100%{transform:scale(1)}12%{transform:scale(1.07)}24%{transform:scale(.98)}32%{transform:scale(1.04)}}"
        ".fl{animation:fl 9s linear infinite}"
        "@keyframes fl{from{transform:translateY(60px);opacity:0}15%{opacity:.6}to{transform:translateY(-260px);opacity:0}}"
    )
    ticks = "".join(f'<line x1="{num(cx + k * 4 * scale)}" y1="{num(cy - 3)}" x2="{num(cx + k * 4 * scale)}" y2="{num(cy + 3)}"/>' for k in range(-4, 5) if k) + "".join(f'<line x1="{num(cx - 3)}" y1="{num(cy + k * 4 * scale)}" x2="{num(cx + 3)}" y2="{num(cy + k * 4 * scale)}"/>' for k in range(-4, 5) if k)
    axes = f'<g stroke="{p.muted}" stroke-width="1" opacity=".5"><line x1="{num(cx - 150)}" y1="{cy}" x2="{num(cx + 150)}" y2="{cy}"/><line x1="{cx}" y1="22" x2="{cx}" y2="298"/>{ticks}</g>'
    def tiny(x: float, y: float, index: int) -> str:
        size = 0.42 if index % 2 else 0.6
        return f'<path class="fl" transform="translate({num(x)} {num(y)}) scale({size})" d="M0 6C-12 -6 -6 -16 0 -8C6 -16 12 -6 0 6Z" fill="{p.accent(1)}" style="animation-delay:-{scene.rng.uniform(0, 9):.1f}s"/>'
    floating = particles(scene.rng, 12, (680, 200, 1260, 320), tiny)
    body = (
        floating
        + axes
        + f'<g class="hb"><path class="fd" d="{outline}" fill="{p.accent(0)}" opacity=".12" {delay(2.2)}/>'
        + f'<path class="dr" pathLength="1" d="{outline}" fill="none" stroke="{p.accent(0)}" stroke-width="2.6" stroke-linejoin="round" {delay(0.2)}/>'
        + markers
        + "</g>"
    )
    return Art(css, body)


def arc(cx: float, cy: float, radius: float, start: float, end: float) -> str:
    a0, a1 = math.radians(start - 90), math.radians(end - 90)
    large = 1 if end - start > 180 else 0
    return f"M{cx} {cy}L{num(cx + radius * math.cos(a0))} {num(cy + radius * math.sin(a0))}A{radius} {radius} 0 {large} 1 {num(cx + radius * math.cos(a1))} {num(cy + radius * math.sin(a1))}Z"


def art_april(scene: Scene) -> Art:
    p = scene.palette
    cx, cy, radius = 1170.0, 160.0, 74.0
    slices = ((0, 214, p.accent(0)), (214, 300, p.accent(1)), (300, 360, p.accent(2)))
    pie = ""
    for index, (start, end, color) in enumerate(slices):
        middle = math.radians((start + end) / 2 - 90)
        pie += f'<path class="{"ex" if index == 2 else ""}" d="{arc(cx, cy, radius, start, end)}" fill="{color}" stroke="{p.bg}" stroke-width="3" style="--dx:{num(14 * math.cos(middle))}px;--dy:{num(14 * math.sin(middle))}px"/>'
    bars = ""
    for index, value in enumerate((62, 98, 74, 120, 86)):
        x = 704 + index * 44
        bars += f'<rect class="{"tp" if index == 4 else "gy"}" x="{x}" y="{270 - value}" width="30" height="{value}" rx="3" fill="{p.accent(index % 2 * 3)}" opacity=".8" {delay(0.1 * index)}/>'
    legend = ""
    for index, (label, color) in enumerate((("Pie charts", p.accent(0)), ("Also pie charts", p.accent(1)), ("Bars, in denial", p.accent(2)))):
        y = 118 + index * 26
        legend += f'<rect x="960" y="{y - 10}" width="12" height="12" rx="2" fill="{color}"/><text x="980" y="{y}" font-family="{SANS}" font-size="13" fill="{p.muted}">{label}</text>'
    css = (
        ".ex{animation:ex 4s cubic-bezier(.5,0,.3,1) infinite}"
        "@keyframes ex{0%,55%,100%{transform:translate(0,0)}65%,90%{transform:translate(var(--dx),var(--dy))}}"
        ".tp{transform-box:fill-box;transform-origin:50% 100%;animation:tp 5s cubic-bezier(.6,0,.3,1.4) 1s infinite}"
        "@keyframes tp{0%,40%{transform:rotate(0)}55%,85%{transform:rotate(90deg)}100%{transform:rotate(0)}}"
        ".pi{transform-box:fill-box;transform-origin:50% 50%;animation:pi 18s linear infinite}"
        "@keyframes pi{to{transform:rotate(360deg)}}"
    )
    body = (
        gridlines(p, 704, 940, [130, 170, 210, 250])
        + bars
        + baseline(p, 704, 940, 276, 5)
        + f'<g class="pi">{pie}</g>'
        + legend
    )
    return Art(css, body)


def egg_path(cx: float, cy: float, width: float, height: float) -> str:
    pairs = []
    for index in range(48):
        t = index / 48 * math.tau
        x = math.sin(t) * width / 2 * (1 - 0.12 * math.cos(t))
        y = -math.cos(t) * height / 2
        pairs.append((cx + x, cy + y))
    return "M" + " L".join(f"{num(x)} {num(y)}" for x, y in pairs) + "Z"


def art_easter(scene: Scene) -> Art:
    p = scene.palette
    rng = scene.rng
    css = (
        ".eg{transform-box:fill-box;transform-origin:50% 100%;animation:eg 3.4s ease-in-out infinite}"
        "@keyframes eg{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
        ".gr{transform-box:fill-box;transform-origin:50% 100%;animation:gr 2.8s ease-in-out infinite alternate}"
        "@keyframes gr{to{transform:skewX(6deg)}}"
    )
    eggs = ""
    for index, (cx, width, height, shell) in enumerate(((820, 96, 124, p.accent(1)), (960, 112, 146, p.accent(2)), (1100, 92, 118, p.accent(3)))):
        cy = 270 - height / 2
        outline = egg_path(cx, cy, width, height)
        clip = f"egg{index}"
        left, top = cx - width / 2, cy - height / 2
        if index == 0:
            pattern = ""
            for band in range(3):
                y = top + 30 + band * 32
                pairs = [(left + k * width / 10, y + (8 if k % 2 else -8) * (1 if band % 2 else -1)) for k in range(11)]
                pattern += f'<polyline points="{points(pairs)}" fill="none" stroke="{p.bg}" stroke-width="3.2" stroke-linejoin="round"/>'
        elif index == 1:
            pattern = "".join(f'<rect x="{num(left + 8 + k * 12)}" y="{num(cy + 22 - v)}" width="8" height="{num(v)}" rx="1.5" fill="{p.bg}" opacity=".85"/>' for k, v in enumerate((14, 22, 30, 26, 38, 30, 20, 12)))
            pattern += f'<line x1="{num(left)}" y1="{num(cy + 24)}" x2="{num(left + width)}" y2="{num(cy + 24)}" stroke="{p.bg}" stroke-width="2"/>'
            pattern += f'<rect x="{num(left)}" y="{num(top + 22)}" width="{width}" height="6" fill="{p.bg}" opacity=".6"/>'
        else:
            pattern = "".join(f'<circle cx="{num(rng.uniform(left + 8, left + width - 8))}" cy="{num(rng.uniform(top + 14, top + height - 10))}" r="{num(rng.uniform(2.5, 5.5))}" fill="{p.bg}" opacity=".85"/>' for _ in range(18))
        eggs += (
            f'<clipPath id="{clip}"><path d="{outline}"/></clipPath>'
            f'<g class="eg" style="animation-delay:-{index * 1.1:.1f}s"><path d="{outline}" fill="{shell}"/><g clip-path="url(#{clip})">{pattern}</g></g>'
        )
    grass = ""
    x = 690.0
    while x < WIDTH - 10:
        height = rng.uniform(10, 34)
        grass += f'<rect class="gr" x="{num(x)}" y="{num(282 - height)}" width="4" height="{num(height)}" rx="2" fill="{p.accent(0)}" opacity="{rng.uniform(.45, .9):.2f}" style="animation-delay:-{rng.uniform(0, 3):.1f}s"/>'
        x += rng.uniform(5, 9)
    return Art(css, gridlines(p, 700, 1220, [90, 140, 190]) + eggs + grass + baseline(p, 690, 1260, 284, 14))


def art_halloween(scene: Scene) -> Art:
    p = scene.palette
    rng = scene.rng
    css = (
        ".fm{transform-box:fill-box;transform-origin:50% 100%;animation:fm .9s ease-in-out infinite alternate}"
        "@keyframes fm{0%{transform:scale(1,1) skewX(0)}50%{transform:scale(.9,1.12) skewX(4deg)}100%{transform:scale(1.05,.94) skewX(-3deg)}}"
        ".bt{animation:bt 16s linear infinite}"
        "@keyframes bt{from{transform:translate(-120px,30px)}50%{transform:translate(260px,-20px)}to{transform:translate(640px,25px)}}"
        ".wg{transform-box:fill-box;transform-origin:50% 50%;animation:wg .35s ease-in-out infinite alternate}"
        "@keyframes wg{to{transform:scaleY(.3)}}"
    )
    moon_color = p.accent(3)
    moon = (
        f'<defs><radialGradient id="mg"><stop offset=".55" stop-color="{moon_color}" stop-opacity=".35"/><stop offset="1" stop-color="{moon_color}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="1150" cy="86" r="86" fill="url(#mg)"/><circle cx="1150" cy="86" r="48" fill="{moon_color}"/>'
        f'<circle cx="1136" cy="74" r="8" fill="{p.bg}" opacity=".18"/><circle cx="1166" cy="100" r="11" fill="{p.bg}" opacity=".15"/><circle cx="1160" cy="66" r="5" fill="{p.bg}" opacity=".18"/>'
    )
    candles = ""
    levels = (214, 190, 198, 176, 186, 160, 170, 148, 156, 134, 142)
    for index in range(len(levels) - 1):
        x = 720 + index * 42
        open_, close = float(levels[index]), float(levels[index + 1])
        high = min(open_, close) - rng.uniform(8, 20)
        low = max(open_, close) + rng.uniform(8, 18)
        rising = close < open_
        color = p.accent(0) if rising else p.accent(1)
        top, bottom = min(open_, close), max(open_, close)
        candles += f'<g class="gy" {delay(0.06 * index)}><line x1="{x + 11}" y1="{num(high)}" x2="{x + 11}" y2="{num(low)}" stroke="{p.muted}" stroke-width="1.6"/><rect x="{x}" y="{num(top)}" width="22" height="{num(max(bottom - top, 4))}" rx="2" fill="{color}"/></g>'
        if rising:
            candles += f'<path class="fm" d="M{x + 11} {num(high - 2)}c-7 -6 -6 -14 0 -22c6 8 7 16 0 22z" fill="{p.accent(3)}" style="animation-delay:-{rng.uniform(0, 1):.2f}s"/><path class="fm" d="M{x + 11} {num(high - 3)}c-3 -3 -3 -8 0 -12c3 4 3 9 0 12z" fill="{p.accent(0)}" style="animation-delay:-{rng.uniform(0, 1):.2f}s"/>'
    bats = ""
    for index, (y, scale, start) in enumerate(((70, 1.0, 0.0), (120, 0.7, -5.0), (48, 0.55, -10.0))):
        bats += (
            f'<g class="bt" style="animation-delay:{start:.1f}s"><g transform="translate(700 {y}) scale({scale})">'
            f'<path class="wg" d="M0 0c-8 -10 -18 -10 -26 -4c6 0 9 4 9 8c-4 -2 -8 -2 -10 2c8 -1 16 0 27 -6zM0 0c8 -10 18 -10 26 -4c-6 0 -9 4 -9 8c4 -2 8 -2 10 2c-8 -1 -16 0 -27 -6z" fill="{p.ink}" opacity=".85"/>'
            f'<ellipse cx="0" cy="0" rx="4" ry="6" fill="{p.ink}"/></g></g>'
        )
    return Art(css, moon + gridlines(p, 706, 1150, [120, 170, 220]) + candles + baseline(p, 706, 1150, 276, 10) + bats)


def art_end_of_year(scene: Scene) -> Art:
    p = scene.palette
    commits = list(scene.commits) if any(scene.commits) else [40, 55, 48, 70, 62, 90, 84, 110, 96, 120, 132, 150]
    peak = max(commits) or 1
    x0, base, width, gap = 724.0, 262.0, 28.0, 12.0
    bars = ""
    labels = ""
    tops: list[tuple[float, float]] = []
    best = commits.index(peak)
    for index, value in enumerate(commits):
        x = x0 + index * (width + gap)
        height = max(value / peak * 170, 3)
        color = p.accent(1) if index == best else p.accent(0)
        bars += f'<rect class="gy" x="{num(x)}" y="{num(base - height)}" width="{width}" height="{num(height)}" rx="3" fill="{color}" opacity="{1 if index == best else 0.55}" {delay(0.07 * index)}/>'
        labels += f'<text x="{num(x + width / 2)}" y="{base + 22}" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{p.muted}">{"JFMAMJJASOND"[index]}</text>'
        tops.append((x + width / 2, base - height))
    bx, by = tops[best]
    callout = (
        f'<g class="fd" {delay(1.4)}><line x1="{num(bx)}" y1="{num(by - 6)}" x2="{num(bx)}" y2="{num(by - 26)}" stroke="{p.accent(1)}" stroke-width="1.5"/>'
        f'<text x="{num(bx)}" y="{num(by - 32)}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="600" fill="{p.ink}">{peak:,} commits</text></g>'
    )
    confetti_css, confetti_body = confetti(scene, 26)
    return Art(confetti_css, gridlines(p, 712, 1206, [92, 134, 176, 218]) + bars + callout + labels + baseline(p, 712, 1206, base, 12), confetti_body)


def art_anniversary(scene: Scene) -> Art:
    p = scene.palette
    years = max(1, int(scene.values.get("years", "1") or 1))
    cx, base = 990.0, 272.0
    tiers = ((300, 52, p.accent(0)), (226, 46, p.accent(2)), (150, 40, p.accent(0)))
    cake = ""
    y = base
    for index, (width, height, color) in enumerate(tiers):
        y -= height
        cake += f'<g class="gy" {delay(0.2 * index)}><rect x="{num(cx - width / 2)}" y="{num(y)}" width="{width}" height="{height}" rx="4" fill="{color}"/>'
        drips = "".join(f'<rect x="{num(cx - width / 2 + 10 + k * (width - 20) / 8)}" y="{num(y)}" width="10" height="{8 + (k * 5) % 11}" rx="5" fill="{p.accent(1)}"/>' for k in range(9))
        cake += f'<rect x="{num(cx - width / 2)}" y="{num(y)}" width="{width}" height="6" rx="3" fill="{p.accent(1)}"/>{drips}</g>'
    candles = ""
    count = min(years, 9)
    spread = 22.0
    for index in range(count):
        x = cx - (count - 1) * spread / 2 + index * spread
        candles += (
            f'<g class="fd" {delay(0.8 + 0.1 * index)}><rect x="{num(x - 4)}" y="{num(y - 34)}" width="8" height="34" rx="2" fill="{p.accent(3)}"/>'
            f'<path class="fm" d="M{num(x)} {num(y - 36)}c-7 -6 -6 -14 0 -22c6 8 7 16 0 22z" fill="{p.accent(1)}" style="animation-delay:-{index * 0.17:.2f}s"/></g>'
        )
    css = (
        ".fm{transform-box:fill-box;transform-origin:50% 100%;animation:fm .8s ease-in-out infinite alternate}"
        "@keyframes fm{0%{transform:scale(1,1) skewX(0)}50%{transform:scale(.9,1.12) skewX(4deg)}100%{transform:scale(1.05,.94) skewX(-3deg)}}"
    )
    confetti_css, confetti_body = confetti(scene, 30)
    return Art(css + confetti_css, gridlines(p, 800, 1180, [100, 150, 200]) + cake + candles + baseline(p, 800, 1180, base, 10), confetti_body)


def art_release(scene: Scene) -> Art:
    p = scene.palette
    values = [30, 34, 31, 42, 40, 51, 48, 60, 72, 69, 88, 118]
    x0, base = 720.0, 262.0
    pairs = [(x0 + index * 40, base - value * 1.5) for index, value in enumerate(values)]
    line = smooth(pairs)
    area = line + f"L{num(pairs[-1][0])} {base}L{num(pairs[0][0])} {base}Z"
    lx, ly = pairs[-1]
    label = scene.values.get("release_tag", "new release")
    box_width = max(96.0, len(label) * 8.6 + 28)
    bx = min(lx - box_width / 2, WIDTH - box_width - 24)
    callout = (
        f'<g class="fd" {delay(2.4)}><line x1="{num(lx)}" y1="{num(ly - 10)}" x2="{num(lx)}" y2="{num(ly - 34)}" stroke="{p.accent(1)}" stroke-width="1.5" stroke-dasharray="3 3"/>'
        f'<rect x="{num(bx)}" y="{num(ly - 68)}" width="{num(box_width)}" height="32" rx="8" fill="{p.ink}"/>'
        f'<text x="{num(bx + box_width / 2)}" y="{num(ly - 47)}" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Consolas,monospace" font-size="14" font-weight="600" fill="{p.bg}">{escape(label)}</text></g>'
    )
    body = (
        f'<defs><linearGradient id="ra" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p.accent(0)}" stop-opacity=".25"/><stop offset="1" stop-color="{p.accent(0)}" stop-opacity="0"/></linearGradient></defs>'
        + gridlines(p, 704, 1200, [112, 156, 200, 244])
        + f'<path class="fd" d="{area}" fill="url(#ra)" {delay(1.2)}/>'
        + f'<path class="dr" pathLength="1" d="{line}" fill="none" stroke="{p.accent(0)}" stroke-width="2.8" stroke-linecap="round"/>'
        + "".join(f'<circle class="fd" cx="{num(x)}" cy="{num(y)}" r="3" fill="{p.bg}" stroke="{p.accent(0)}" stroke-width="2" {delay(0.3 + 0.18 * index)}/>' for index, (x, y) in enumerate(pairs[:-1]))
        + f'<circle class="pl" cx="{num(lx)}" cy="{num(ly)}" r="7" fill="{p.accent(1)}" {delay(2.4)}/>'
        + f'<circle class="fd" cx="{num(lx)}" cy="{num(ly)}" r="6" fill="{p.accent(1)}" stroke="{p.bg}" stroke-width="2" {delay(2.2)}/>'
        + callout
        + baseline(p, 704, 1200, 268, 12)
    )
    return Art("", body)


ARTS: dict[str, Callable[[Scene], Art]] = {
    "default": art_default,
    "christmas": art_christmas,
    "new-year": art_new_year,
    "lunar-new-year": art_lunar,
    "valentines": art_valentines,
    "april-fools": art_april,
    "easter": art_easter,
    "halloween": art_halloween,
    "end-of-year": art_end_of_year,
    "anniversary": art_anniversary,
    "release": art_release,
}


def render_banner(art: str, palette: Palette, eyebrow: str, title: str, subtitle: str, values: dict[str, str], commits: tuple[int, ...] = (), seed: int = 7) -> str:
    scene = Scene(palette, values, commits, random.Random(f"{art}:{seed}"))
    drawn = ARTS[art](scene)
    p = palette
    title_size = fit(title, 58, 600, 0.56)
    subtitle_size = fit(subtitle, 20, 600, 0.5)
    texture = f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{p.grid}"/></pattern>'
    label = escape(f"{title}. {subtitle}")
    text = (
        f'<g class="fd">'
        f'<rect x="72" y="98" width="28" height="3" rx="1.5" fill="{p.accent(1)}"/>'
        f'<text x="110" y="104" font-family="{SANS}" font-size="13" font-weight="600" letter-spacing="2.4" fill="{p.muted}">{escape(eyebrow.upper())}</text>'
        f'<text x="70" y="{num(150 + title_size * 0.62)}" font-family="{SERIF}" font-size="{num(title_size)}" font-weight="700" fill="{p.ink}">{escape(title)}</text>'
        f'<text x="72" y="{num(150 + title_size * 0.62 + 42)}" font-family="{SANS}" font-size="{num(subtitle_size)}" fill="{p.muted}">{escape(subtitle)}</text>'
        "</g>"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{label}">'
        f"<title>{label}</title>"
        f"<style>{BASE_CSS}{drawn.css}</style>"
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p.bg}"/><stop offset="1" stop-color="{p.bg2}"/></linearGradient>{texture}'
        f'<clipPath id="frame"><rect width="{WIDTH}" height="{HEIGHT}" rx="20"/></clipPath></defs>'
        f'<g clip-path="url(#frame)">'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg)"/>'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#dots)" opacity=".7"/>'
        f"{drawn.back}{drawn.body}{text}</g>"
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="19.5" fill="none" stroke="{p.grid}"/>'
        "</svg>\n"
    )
