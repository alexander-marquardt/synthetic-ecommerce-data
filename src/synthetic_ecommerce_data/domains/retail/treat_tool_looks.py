"""Which drawing each cupcake, screwdriver, doughnut, strawberry and mushroom product gets
(gen#1197): none yet, so each keeps the motif of :mod:`kit_motifs`."""

from __future__ import annotations

from typing import Any

LOOKS: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {}


def look(rec: dict[str, Any]) -> str | None:
    return None


def count(rec: dict[str, Any]) -> int | None:
    return None


def params(rec: dict[str, Any], sku: dict[str, Any]) -> dict[str, str]:
    return {}


def drawings() -> dict[str, Any]:
    return {}
