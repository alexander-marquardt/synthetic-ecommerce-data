"""Which changed paths a route of the review rules map matches (#10593, #20541).

``scripts/review_rules_for.py`` asks this for every route and every path. A
pattern ending ``/**`` is a directory prefix; any other pattern is an
``fnmatch`` over the whole path, where ``*`` also crosses ``/``.
"""

from __future__ import annotations

import fnmatch
import functools
import re
from pathlib import Path
from typing import Any

PROCESS_SURFACE = "process-surface"


def matches(pattern: str, path: str) -> bool:
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2])
    return fnmatch.fnmatchcase(path, pattern)


@functools.cache
def any_of(patterns: tuple[str, ...]) -> re.Pattern[str]:
    """One regex that matches a path when :func:`matches` does for any pattern.

    The map check asks every route about every tracked file; pattern by pattern
    that was 23 million ``matches`` calls (#20541). No pattern matches nothing.
    """
    return re.compile(
        "|".join(
            re.escape(pattern[:-2])
            if pattern.endswith("/**")
            else fnmatch.translate(pattern)
            for pattern in patterns
        )
        or r"(?!)"
    )


@functools.cache
def process_surface(root: Path) -> tuple[str, ...]:
    """The process surface, from the one function the process-guard gate reads.

    Imported here because only a ``paths_from`` route needs it.
    """
    import process_guards

    registry = process_guards.load_registry(root / process_guards.REGISTRY_PATH)
    return tuple(process_guards.surface_globs(registry, root))


def route_patterns(route: dict[str, Any], root: Path) -> list[str]:
    patterns: list[str] = list(route.get("paths", []))
    if route.get("paths_from") == PROCESS_SURFACE:
        patterns += process_surface(root)
    return patterns
