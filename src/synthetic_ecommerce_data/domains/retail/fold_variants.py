"""One product per picture (gen#1023): the red stub, which folds nothing."""

from __future__ import annotations

import copy


def _drop(title: str, value: str) -> str:
    return title


def fold(host: dict, made: dict, folded: frozenset[str]) -> tuple[dict, frozenset[str]] | None:
    return copy.deepcopy(host), frozenset()
