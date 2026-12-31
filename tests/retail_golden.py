"""What a retail golden slice test prints when it fails (gen#1394)."""

from __future__ import annotations

from pathlib import Path

#: The deal words of the build the committed golden slices came from, one per line.
RECORD = Path(__file__).parent / "data" / "retail_golden_deal_words.txt"


def deal_words() -> frozenset[str]:
    return frozenset()


def recorded() -> frozenset[str]:
    return frozenset({"unrecorded"})


def check_golden(got: list | str, golden: list | str) -> None:
    assert got == golden
