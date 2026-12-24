from __future__ import annotations

from datetime import date

from seraprofile.snapshot import Release, Repo, Snapshot

RELEASE = Release(
    repo="Sera-workspace",
    tag="v2.8.9.post5",
    name="SeraPlot v2.8.9.post5",
    published=date(2026, 12, 19),
    url="https://example.invalid/r",
)

ENGINE = Repo(
    name="Sera-workspace",
    url="https://example.invalid",
    description="engine",
    stars=3,
    latest=RELEASE,
)

SNAPSHOT = Snapshot(
    repos=(ENGINE,),
    releases=(RELEASE,),
    first_commit=date(2026, 1, 17),
    activity={"2026-08": 717, "2026-12": 239},
)
