from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

FONTS = {
    "sans": "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Arial,sans-serif",
    "serif": "Georgia,'Iowan Old Style','Times New Roman',serif",
    "mono": "ui-monospace,SFMono-Regular,Consolas,monospace",
}

MODES = ("light", "dark")


@dataclass(frozen=True, slots=True)
class Canvas:
    width: int = 1280
    height: int = 320


CANVAS = Canvas()


@dataclass(frozen=True, slots=True)
class Palette:
    bg: str
    bg2: str
    ink: str
    muted: str
    grid: str
    accents: tuple[str, ...]
    dark: bool = False

    @classmethod
    def from_dict(cls, data: Mapping[str, object], *, dark: bool) -> Palette:
        accents = data["accents"]
        assert isinstance(accents, list)

        return cls(
            bg=str(data["bg"]),
            bg2=str(data["bg2"]),
            ink=str(data["ink"]),
            muted=str(data["muted"]),
            grid=str(data["grid"]),
            accents=tuple(str(item) for item in accents),
            dark=dark,
        )

    @classmethod
    def modes(cls, data: Mapping[str, Mapping[str, object]]) -> dict[str, Palette]:
        return {mode: cls.from_dict(data[mode], dark=mode == "dark") for mode in MODES}

    def accent(self, index: int) -> str:
        return self.accents[index % len(self.accents)]
