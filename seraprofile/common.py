from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping
from typing import Any, TypeVar

T = TypeVar("T")
K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


class Inventory(dict[str, T]):
    def register(self, name: str) -> Callable[[T], T]:
        def enlist(entry: T) -> T:
            self[name] = entry
            return entry

        return enlist


def records(kind: Callable[..., T], *rows: tuple[Any, ...]) -> tuple[T, ...]:
    return tuple(kind(*row) for row in rows)


def first(items: Iterable[T], accept: Callable[[T], object] = bool) -> T | None:
    return next((item for item in items if accept(item)), None)


def unique_by(items: Iterable[T], key: Callable[[T], K]) -> Iterator[T]:
    seen: set[K] = set()

    for item in items:
        marker = key(item)

        if marker in seen:
            continue

        seen.add(marker)
        yield item


def merge(
    base: Mapping[K, V],
    extra: Mapping[K, V],
    *,
    combine: Callable[[V, V], V],
    missing: V,
) -> dict[K, V]:
    merged = dict(base)

    for key, value in extra.items():
        merged[key] = combine(value, merged.get(key, missing))

    return merged
