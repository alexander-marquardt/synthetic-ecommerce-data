"""Pack, check and publish the assets of a load release (gen#1575)."""

from __future__ import annotations

from pathlib import Path

ASSETS = ("flat.jsonl.gz", "retail.tar.gz", "industrial.tar.gz")


def problems(directory: Path) -> list[str]:
    """What is wrong with the assets in ``directory``."""
    return []
