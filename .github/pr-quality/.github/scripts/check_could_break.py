"""Refuse a PR body without a sound ``What this could break:`` line (#15977).

A fix that breaks what else reads the code it changed merges unseen when its
author never had to name that code. Every PR body says what the change could
affect: the callers, data, jobs or repos, or ``nothing outside <scope>`` and why.
The template, ``scripts/pr_open.py draft`` and make_brief's impl and fix text
ask for the line; this check refuses a body that left it out.

The rules are agent-ops' ``vm/agent_ops_ci.could_break_problem`` (agent-ops#1943),
so one body passes or fails in every fleet repo:

1. HTML comments and code fences are removed first; a line inside one is not read.
2. The first line that starts ``What this could break:`` is read.
3. Refused: no such line, an empty value, a template placeholder (``<...>``
   outside a backticked code span: a span quotes a name, #16778), or a bare
   ``nothing`` / ``none`` / ``n/a`` / dashes. ``nothing outside <scope>`` passes only with its why after ``:``, ``;``, ``,``, a dash, ``(``,
   ``because`` or ``since``.

Who passes without the line: a PR opened before :data:`SINCE` (``--pr-created-at``,
the API's ``createdAt``), which no one asked for it; and a body by an account on
``check_pr_body_length.BOT_AUTHOR_LOGINS`` (``--pr-author``), which no person
writes. An empty ``--pr-created-at`` is a PR not yet opened (``pr_open.py check``)
and is judged.

Where it runs: the ``audit-grep`` job on elastic/prism, and
``reusable-customer-names.yaml``, which every sister repository calls on its
pull requests. What it cannot see: whether the named reach is the true one; the
reviewer checks that against the diff.

Exit status: 0 pass, 1 refuse, 3 could not judge (an unreadable body file or an
unparseable ``--pr-created-at``).
"""
# evasion-kit-exempt: it judges the prose of one PR body, never a tree path; its layout variants are tested by hand in tests/test_pr_body_could_break_line.py

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

from check_docs_impact import could_not_judge
from check_pr_body_length import BOT_AUTHOR_LOGINS

GATE = "could-break"

COULD_BREAK = "What this could break:"

#: A PR opened before this is not refused: none of its authors was asked for the
#: line. It is agent-ops' ``COULD_BREAK_SINCE``, when v3's briefs began asking
#: every fleet PR for the line, so one PR is judged alike in every repo (#15977);
#: tests/fixtures/could_break_15977.json records it beside the copied cases.
SINCE = "2026-11-17T06:00:00Z"

_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1", re.S | re.M)
_COULD_BREAK_RE = re.compile(
    r"^[ \t]*" + re.escape(COULD_BREAK) + r"(?P<value>.*)$", re.M
)
_PLACEHOLDER_RE = re.compile(r"<[^<>\n]+>")
#: A code span: a run of backticks up to the next run of the same length.
_CODE_SPAN_RE = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
_NOTHING_RE = re.compile(r"^(?:nothing|none|n/?a)\b|^-+$", re.I)
_NOTHING_OUTSIDE_RE = re.compile(
    r"^nothing outside\s+\S.*?(?::|;|,|\s[—–-]\s|\s\(|\sbecause\s|\ssince\s)"
    r"(?P<why>.*\w.*)$",
    re.I,
)

FORM = (
    "name the callers, data, jobs or repos the change could affect, "
    "or `nothing outside <scope>` and why"
)


def readable(body: str | None) -> str:
    """The body as a reader sees it: no HTML comment, no fenced block.

    Shared with check_dependency_lines.py, so a line the template's comment or
    a quoted example holds is read by neither gate (#16294).
    """
    return _FENCE_RE.sub("", _COMMENT_RE.sub("", (body or "").replace("\r\n", "\n")))


def problem(body: str | None) -> str | None:
    """Why the body's ``What this could break:`` line is not sound, or None."""
    text = readable(body)
    found = _COULD_BREAK_RE.search(text)
    value = found.group("value").strip() if found else None
    if value is None:
        return f"no `{COULD_BREAK}` line in the body: {FORM}"
    if not value:
        return f"the `{COULD_BREAK}` line is empty: {FORM}"
    if _PLACEHOLDER_RE.search(_CODE_SPAN_RE.sub("", value)):
        return f"the `{COULD_BREAK}` line still holds a template placeholder: {FORM}"
    if _NOTHING_RE.match(value) and not _NOTHING_OUTSIDE_RE.match(value):
        return (
            f"the `{COULD_BREAK}` line says nothing without its scope and why: {FORM}"
        )
    return None


def opened_before_since(created_at: str) -> bool:
    """Whether a PR opened at ``created_at`` (ISO 8601) predates :data:`SINCE`; ValueError if unparseable."""
    opened = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    return opened < datetime.fromisoformat(SINCE.replace("Z", "+00:00"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--pr-body-file", required=True, type=Path, help="The live PR body."
    )
    parser.add_argument(
        "--pr-author",
        default="",
        help="The PR author's login, from the API; a bot passes.",
    )
    parser.add_argument(
        "--pr-created-at",
        default="",
        help="The PR's createdAt, from the API; empty is a PR not yet opened, which is judged.",
    )
    args = parser.parse_args(argv)
    try:
        body = args.pr_body_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        return could_not_judge(GATE, f"the body file could not be read ({error})")
    created = args.pr_created_at.strip()
    try:
        exempt = bool(created) and opened_before_since(created)
    except ValueError:
        return could_not_judge(
            GATE, f"--pr-created-at {created!r} is not an ISO 8601 time"
        )
    if exempt:
        print(
            f"{GATE}: not judged, the PR was opened at {created}, before {SINCE} (#15977)"
        )
        return 0
    if args.pr_author in BOT_AUTHOR_LOGINS:
        print(f"{GATE}: not judged, {args.pr_author} writes its own body (#15977)")
        return 0
    found = problem(body)
    if found is None:
        print(f"{GATE}: the `{COULD_BREAK}` line is sound")
        return 0
    print(f"{GATE}: {found} (#15977)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
