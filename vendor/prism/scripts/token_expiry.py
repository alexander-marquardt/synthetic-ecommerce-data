"""Prompt-cache expiries in an agent transcript (#11945).

The prompt cache lives 300 s after its last read. A model call that comes later
re-creates the whole carried context at the write price, so a wait that outlives
the cache is the costliest idle an agent can have (#11782, #11818). #11873
measured the fix with a throwaway script; this module is that measurement as
code, so the next window can be compared with it.

An EXPIRY is a model call (requests grouped by id) that comes 300 s or more
after the previous call, whose cache read is under half the previous call's
context and whose cache creation is over a quarter of it. The context is the
input plus the cache read plus the cache creation tokens of a call.

Each expiry carries what the transcript shows about the call BEFORE it, the one
whose result the agent waited for:

* ``after_wait``: it ran a foreground Bash call that waits on a background run
  (``agent_wait``, ``agent_wait_ci``, ``agent_clone_wait``, or a ``sleep``,
  ``until``, ``while`` or ``for`` loop);
* ``after_over_cap``: it ran a foreground Bash call whose ``timeout`` is above
  the 290,000 ms cap that keeps a wait inside the cache (#11782).

``token_baseline.py`` feeds every assistant record to an ``ExpiryTracker`` in
its one pass over a transcript and writes ``summary_rows`` into ``summary.csv``;
Docs: token-usage lists the rows. No transcript text
is kept: only numbers and flags.
"""

from __future__ import annotations

import datetime as dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple, Protocol

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompt_cache_wait import (  # noqa: E402  (path set up just above)
    CACHE_TTL_SECS,
    FOREGROUND_TIMEOUT_CAP_MS,
    is_over_cap,
    runs_in_background,
)

# A call this many seconds after the previous one finds the cache expired.
GAP_SECONDS = CACHE_TTL_SECS
# The first gap band is GAP_SECONDS up to and including this; longer is the second.
BAND_SECONDS = 600
# The most a foreground Bash call may wait for, in ms: inside the cache (#11782).
OVER_CAP_MS = FOREGROUND_TIMEOUT_CAP_MS

# A command that waits on a background run: a wait helper (itself, or as the
# script ``python3 .../agent_wait_ci.py``), a loop or a sleep, each opening a
# command (not the word inside a message or an argument).
WAIT_COMMAND = re.compile(
    r"(?:^|[;&|(\n])\s*(?:agent_run\s+)?"
    r"(?:(?:until|while|for|sleep)\b|(?:python3?\s+\S*/)?agent_(?:clone_)?wait\w*)"
)


class Expiry(NamedTuple):
    gap_seconds: float
    recreated: int
    after_wait: bool
    after_over_cap: bool


@dataclass
class ExpiryStats:
    expiries: list[Expiry] = field(default_factory=list)
    over_cap_timeouts: int = 0


class _Counted(Protocol):
    t0: str
    t1: str
    expiry: ExpiryStats


def is_expiry(
    gap_seconds: float, previous_context: int, cache_read: int, cache_creation: int
) -> bool:
    """The #11873 definition: a late call that read little and re-created much."""
    return (
        gap_seconds >= GAP_SECONDS
        and cache_read * 2 < previous_context
        and cache_creation * 4 > previous_context
    )


@dataclass
class _Call:
    when: dt.datetime | None
    context: int = 0
    read: int = 0
    created: int = 0
    waits: bool = False
    over_cap: int = 0


def parse_time(value: object) -> dt.datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


class ExpiryTracker:
    """Folds the assistant records of one transcript into expiries."""

    def __init__(self) -> None:
        self._calls: dict[str, _Call] = {}

    def add(self, key: str, timestamp: str | None, message: dict) -> None:
        """One assistant record; records sharing ``key`` are one model call."""
        call = self._calls.get(key)
        if call is None:
            call = self._calls[key] = _Call(parse_time(timestamp))
        usage = message.get("usage") or {}
        call.read = int(usage.get("cache_read_input_tokens") or 0)
        call.created = int(usage.get("cache_creation_input_tokens") or 0)
        call.context = int(usage.get("input_tokens") or 0) + call.read + call.created
        content = message.get("content")
        for block in content if isinstance(content, list) else []:
            if not (isinstance(block, dict) and block.get("name") == "Bash"):
                continue
            tool_input = block.get("input")
            if not isinstance(tool_input, dict) or runs_in_background(tool_input):
                continue
            call.waits = call.waits or bool(
                WAIT_COMMAND.search(str(tool_input.get("command") or ""))
            )
            timeout = tool_input.get("timeout")
            if is_over_cap(timeout):
                call.over_cap += 1

    def stats(self) -> ExpiryStats:
        stats = ExpiryStats()
        previous: _Call | None = None
        for call in self._calls.values():
            stats.over_cap_timeouts += call.over_cap
            if previous and previous.when and call.when:
                gap = (call.when - previous.when).total_seconds()
                if is_expiry(gap, previous.context, call.read, call.created):
                    stats.expiries.append(
                        Expiry(
                            gap,
                            call.created,
                            previous.waits,
                            previous.over_cap > 0,
                        )
                    )
            previous = call
        return stats


def _share(part: int, whole: int) -> str:
    return f"{part / whole:.4f}" if whole else ""


def summary_rows(agents: list[_Counted]) -> dict[str, object]:
    """The ``summary.csv`` rows for the agents of a window, in written order."""
    expiries = [e for agent in agents for e in agent.expiry.expiries]
    recreated = sum(e.recreated for e in expiries)
    starts = [t for t in (parse_time(a.t0) for a in agents) if t]
    ends = [t for t in (parse_time(a.t1) for a in agents) if t]
    days = (max(ends) - min(starts)).total_seconds() / 86400 if starts and ends else 0
    waited = sum(1 for e in expiries if e.after_wait)
    return {
        "prompt_cache_expiries": len(expiries),
        "prompt_cache_expiries_per_agent": f"{len(expiries) / len(agents):.2f}"
        if agents
        else "",
        "prompt_cache_expiries_gap_300_600s": sum(
            1 for e in expiries if e.gap_seconds <= BAND_SECONDS
        ),
        "prompt_cache_expiries_gap_over_600s": sum(
            1 for e in expiries if e.gap_seconds > BAND_SECONDS
        ),
        "prompt_cache_expiries_after_foreground_wait": waited,
        "prompt_cache_expiries_after_foreground_wait_share": _share(
            waited, len(expiries)
        ),
        "prompt_cache_expiries_after_over_cap_timeout": sum(
            1 for e in expiries if e.after_over_cap
        ),
        "prompt_cache_recreated_tokens": recreated,
        "prompt_cache_recreated_tokens_per_day": round(recreated / days)
        if days > 0
        else "",
        "prompt_cache_foreground_timeouts_over_cap": sum(
            a.expiry.over_cap_timeouts for a in agents
        ),
    }
