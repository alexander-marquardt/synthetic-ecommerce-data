"""The templates built once a ``baseline`` while a hold is open (#1035)."""

from __future__ import annotations

import contextlib
import functools
import pickle
from collections.abc import Callable, Iterator

_HELD: list[dict[bool, bytes]] = []


@contextlib.contextmanager
def held() -> Iterator[None]:
    """A nested hold shares the outer one."""
    if _HELD:
        yield
        return
    _HELD.append({})
    try:
        yield
    finally:
        _HELD.clear()


def shared(build: Callable[[bool], list[dict]]) -> Callable[..., list[dict]]:
    """``build``, called once a ``baseline`` inside :func:`held`; each caller gets a copy."""

    @functools.wraps(build)
    def templates(baseline: bool = True) -> list[dict]:
        if not _HELD:
            return build(baseline)
        kept = _HELD[0]
        if baseline not in kept:
            kept[baseline] = pickle.dumps(build(baseline), pickle.HIGHEST_PROTOCOL)
        copied: list[dict] = pickle.loads(kept[baseline])  # bytes this process pickled
        return copied

    return templates
