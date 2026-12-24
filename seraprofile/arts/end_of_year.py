from __future__ import annotations

from functools import partial

from ..svg import Point, delay, group, line, num, rect, text
from ..theme import FONTS
from .base import Drawing, register
from .effects import Celebration

SAMPLE_COMMITS = (40, 55, 48, 70, 62, 90, 84, 110, 96, 120, 132, 150)

INITIALS = "JFMAMJJASOND"


@register("end-of-year")
class YearInReview(Celebration):
    confetti = 26
    x0 = 724.0
    base = 262.0
    width = 28.0
    gap = 12.0

    @property
    def commits(self) -> list[int]:
        commits = self.scene.commits
        return list(commits) if any(commits) else list(SAMPLE_COMMITS)

    def month(self, index: int, value: int, *, peak: int, best: int) -> tuple[str, str, Point]:
        x = self.x0 + index * (self.width + self.gap)
        height = max(value / peak * 170, 3)
        highlight = index == best

        bar = rect(
            class_="gy",
            x=num(x),
            y=num(self.base - height),
            width=self.width,
            height=num(height),
            rx="3",
            fill=self.accent(1 if highlight else 0),
            opacity=1 if highlight else 0.55,
            style=delay(0.07 * index),
        )

        label = text(
            INITIALS[index],
            x=num(x + self.width / 2),
            y=self.base + 22,
            text_anchor="middle",
            font_family=FONTS["sans"],
            font_size="12",
            fill=self.palette.muted,
        )

        return bar, label, (x + self.width / 2, self.base - height)

    def callout(self, point: Point, peak: int) -> str:
        bx, by = point

        stem = line(
            x1=num(bx),
            y1=num(by - 6),
            x2=num(bx),
            y2=num(by - 26),
            stroke=self.accent(1),
            stroke_width="1.5",
        )

        caption = text(
            f"{peak:,} commits",
            x=num(bx),
            y=num(by - 32),
            text_anchor="middle",
            font_family=FONTS["sans"],
            font_size="13",
            font_weight="600",
            fill=self.palette.ink,
        )

        return group(
            stem,
            caption,
            class_="fd",
            style=delay(1.4),
        )

    def front(self) -> Drawing:
        commits = self.commits
        peak = max(commits) or 1
        best = commits.index(peak)

        measure = partial(self.month, peak=peak, best=best)
        months = [measure(index, value) for index, value in enumerate(commits)]

        bars, labels, tops = zip(*months, strict=True)

        body = (
            self.gridlines((712, 1206), (92, 134, 176, 218)),
            "".join(bars),
            self.callout(tops[best], peak),
            "".join(labels),
            self.baseline((712, 1206), self.base, 12),
        )

        return Drawing(body="".join(body))
