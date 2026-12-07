#!/usr/bin/env python3
"""A PR body names what the change could break (synthetic-ecommerce-data#1043).

    python3 scripts/could_break_gate.py --pr 1400        # the live PR body and its opening time
    python3 scripts/could_break_gate.py --body-file body.md --created 2026-12-05T09:00:00Z

``--pr`` takes a pull request number or a head branch, as ``gh pr view`` does. The CI job
``could-break`` runs it on every pull request; a fix is an edit of the body and a re-run of the job.

The first ``What this could break:`` line outside an HTML comment or a code fence is read. It
names the callers, data, jobs or repos the change could affect (a generation, golden-catalog/, a
sister repo that reads the generated data), or says ``nothing outside <scope>`` and why. A PR
opened from ``CUTOFF`` is refused when that line is missing or empty, still holds a template
placeholder (``<...>`` outside an inline code span, or ``nothing outside <scope>`` with its
``<scope>`` unfilled, in a code span or not), or
is a bare ``nothing`` / ``none`` / ``n/a`` / ``-``. The cutoff is
when ``.github/pull_request_template.md`` started asking for the line (#1324), so no PR is held
for a line its template never asked for.

These are the cases of agent-ops' ``vm/agent_ops_ci.could_break_problem`` (agent-ops#1943), and
its patterns are copied here: change one, change the other. One difference: here a ``<...>``
inside an inline code span is not a placeholder (a line may name an SVG tag such as ``<defs>``,
or mention the template's ``<scope>``), except where the line opens ``nothing outside <scope>``
with the scope unfilled; agent-ops reads any ``<...>`` as one.

Exit status: 0 sound (or opened before the cutoff), 1 refused, 2 a usage error, 3 could not judge
(a ``gh`` that did not answer, a body file that cannot be read). Could not judge is never a pass.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

COULD_BREAK = "What this could break:"
#: #1324's merge: the PR template has asked for the line since then.
CUTOFF = "2026-12-03T13:54:42Z"
ISSUE = "synthetic-ecommerce-data#1043"

_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1", re.S | re.M)
_COULD_BREAK_RE = re.compile(r"^[ \t]*" + re.escape(COULD_BREAK) + r"(?P<value>.*)$", re.M)
_PLACEHOLDER_RE = re.compile(r"<[^<>\n]+>")
#: An inline code span (`` `<defs>` ``): a tag named in one is not a left-over placeholder.
_CODE_SPAN_RE = re.compile(r"(`+)[^`\n].*?\1")
#: The template's ``nothing outside <scope>`` left unfilled, backticked or not: a placeholder even
#: in a code span. A line that only mentions ``<scope>`` elsewhere is not refused for it.
_UNFILLED_SCOPE_RE = re.compile(r"^`*nothing outside\s+`*<scope>", re.I)
_NOTHING_RE = re.compile(r"^(?:nothing|none|n/?a)\b|^-+$", re.I)
_NOTHING_OUTSIDE_RE = re.compile(
    r"^nothing outside\s+\S.*?(?::|;|,|\s[—–-]\s|\s\(|\sbecause\s|\ssince\s)"
    r"(?P<why>.*\w.*)$",
    re.I,
)
_FORM = (
    "name the callers, data, jobs or repos the change could affect, "
    "or `nothing outside <scope>` and why"
)


class CouldNotJudge(Exception):
    """The body or its opening time could not be read."""


def could_break_problem(body: str | None) -> str | None:
    """Why the body's ``What this could break:`` line is not sound, or None."""
    text = _FENCE_RE.sub("", _COMMENT_RE.sub("", body or ""))
    found = _COULD_BREAK_RE.search(text)
    if not found:
        return f"no `{COULD_BREAK}` line in the body: {_FORM} ({ISSUE})"
    value = found.group("value").strip()
    if not value:
        return f"the `{COULD_BREAK}` line is empty: {_FORM} ({ISSUE})"
    if _PLACEHOLDER_RE.search(_CODE_SPAN_RE.sub("", value)) or _UNFILLED_SCOPE_RE.match(value):
        return f"the `{COULD_BREAK}` line still holds a template placeholder: {_FORM} ({ISSUE})"
    if _NOTHING_RE.match(value) and not _NOTHING_OUTSIDE_RE.match(value):
        return f"the `{COULD_BREAK}` line says nothing without its scope and why: {_FORM} ({ISSUE})"
    return None


def _when(stamp: str) -> datetime:
    try:
        return datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError as err:
        raise CouldNotJudge(f"{stamp!r} is not an ISO 8601 time: {err}") from err


def opened_from_cutoff(created: str) -> bool:
    """True when a PR opened at ``created`` is held to the line."""
    return _when(created) >= _when(CUTOFF)


def live_pull_request(ref: str) -> tuple[str, str]:
    """The PR's body and opening time, read from the API now, not from the event payload."""
    try:
        done = subprocess.run(
            ["gh", "pr", "view", ref, "--json", "body,createdAt"],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        raise CouldNotJudge(f"gh did not answer for pull request {ref}: {err}") from err
    if done.returncode != 0:
        raise CouldNotJudge(f"gh pr view {ref} failed ({done.returncode}): {done.stderr.strip()}")
    try:
        payload = json.loads(done.stdout)
        return str(payload["body"] or ""), str(payload["createdAt"])
    except (ValueError, KeyError, TypeError) as err:
        raise CouldNotJudge(f"gh pr view {ref} gave no body and createdAt: {err}") from err


def judge(body: str, created: str, where: str) -> tuple[int, str]:
    """(exit status, the line to print) for a body opened at ``created``."""
    if not opened_from_cutoff(created):
        return 0, f"could-break: PASS {where} was opened {created}, before the cutoff {CUTOFF}"
    problem = could_break_problem(body)
    if problem:
        return 1, (
            f"could-break: FAIL {where}: {problem}. Edit the body and re-run the could-break job."
        )
    return 0, f"could-break: PASS {where} names what it could break"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--pr", help="a pull request number or head branch, as `gh pr view` takes")
    source.add_argument("--body-file", help="a PR body to judge, with --created")
    parser.add_argument("--created", help="when the PR was opened (ISO 8601), with --body-file")
    args = parser.parse_args(argv)
    if args.body_file and not args.created:
        parser.error("--body-file needs --created")
    try:
        if args.pr:
            body, created = live_pull_request(args.pr)
            where = f"pull request {args.pr}"
        else:
            try:
                body = Path(args.body_file).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as err:
                raise CouldNotJudge(f"{args.body_file} cannot be read: {err}") from err
            created, where = args.created, args.body_file
        status, line = judge(body, created, where)
    except CouldNotJudge as err:
        print(f"could-break: COULD NOT JUDGE: {err}")
        return 3
    print(line)
    return status


if __name__ == "__main__":
    sys.exit(main())
