#!/usr/bin/env python3
"""Waits never outlive the prompt cache (#11782).

The prompt cache lives ``CACHE_TTL_SECS`` past an agent's last model call. A
Bash call that blocks longer lets it expire, and the next call re-writes the
agent's whole context. Measured over 2.86 days: 2,324 expiries, 99.8% of them
after a gap of 300 s or more following a Bash call, about 31% of all sub-agent
spend. So every wait helper ends by ``WAIT_CEILING_SECS`` and says
``STILL_RUNNING`` (call again), and the PreToolUse guard
(``.claude/hooks/guard-root-worktree.py``) asks ``foreground_wait_refusal`` of
each dispatched agent's Bash call. It refuses, unless ``run_in_background``:

* a ``timeout`` over ``FOREGROUND_TIMEOUT_CAP_MS``, which leaves room for a
  270 s wait and its start-up, under the cache's life;
* a call that runs ``agent_heavy`` without ``--short``: a heavy run waits for
  the lock and then runs for minutes, whatever the timeout says.

What it cannot see: a background run the agent then waits on idle, without a
poll; a wait inside a script the call runs; a long command with a timeout
under the cap, which the harness ends at that timeout.
"""

from __future__ import annotations

import re
import shlex

CACHE_TTL_SECS = 300
WAIT_CEILING_SECS = 270
FOREGROUND_TIMEOUT_CAP_MS = 290_000
RULE = "prompt-cache-wait"
HEAVY = "agent_heavy"
# The words after which a word is in command position.
_COMMAND_START = {"&&", "||", ";", "|", "(", "{", "then", "do", "else", "agent_run"}
_ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=.*")
POLL = f"`agent_wait {WAIT_CEILING_SECS} <label> -- grep -q '<its last line>' <its output file>`"


def _foreground_heavy(command: str) -> bool:
    """True when *command* runs ``agent_heavy`` without ``--short``."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        words = list(lexer)
    except ValueError:  # an unbalanced quote: nothing to read
        return False
    for i, word in enumerate(words):
        before = words[i - 1] if i else "&&"
        if word != HEAVY or not (
            before in _COMMAND_START or _ASSIGNMENT.fullmatch(before)
        ):
            continue
        own = words[i + 1 : words.index("--", i) if "--" in words[i:] else None]
        if "--short" not in own:
            return True
    return False


def runs_in_background(tool_input: dict) -> bool:
    """True when the Bash call is launched in the background (the harness's rule)."""
    return tool_input.get("run_in_background") in (True, "true")


def is_over_cap(timeout: object) -> bool:
    """True when *timeout* (ms) is a number above the foreground cap."""
    return (
        isinstance(timeout, int | float)
        and not isinstance(timeout, bool)
        and timeout > FOREGROUND_TIMEOUT_CAP_MS
    )


def foreground_wait_refusal(tool_input: dict) -> str | None:
    """Why a dispatched agent's Bash call would idle past the cache, else None."""
    if runs_in_background(tool_input):
        return None
    timeout = tool_input.get("timeout")
    if is_over_cap(timeout):
        return (
            f"its foreground timeout is {int(timeout)} ms, over the "
            f"{FOREGROUND_TIMEOUT_CAP_MS} ms cap"
        )
    if _foreground_heavy(str(tool_input.get("command") or "")):
        return f"it runs `{HEAVY}` in the foreground (only `--short` may)"
    return None


def advice() -> str:
    """The refusal's remedy, one sentence."""
    return (
        f"The prompt cache expires {CACHE_TTL_SECS} s after your last call, and "
        "the call after re-writes your whole context. Run it with "
        f"run_in_background, then poll in foreground calls of at most "
        f"{WAIT_CEILING_SECS} s: {POLL}; `agent_wait_ci` and `agent_clone_wait` "
        "end by 270 s on their own and say STILL_RUNNING: call them again."
    )
