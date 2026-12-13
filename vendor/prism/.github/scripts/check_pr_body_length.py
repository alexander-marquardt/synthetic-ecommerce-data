"""Cap the length of written prose: PR bodies, comments, issue bodies (#10027, #9980).

Prose is written as output tokens, the dearest kind, and every later agent and
reviewer re-reads it. A PR body states the claim, the proof (commands and
results) and links, and points at evidence rather than retelling it
(``.github/pull_request_template.md``); a comment gives the verdict or the state
and the link (CONTRIBUTING_REVIEW.md); this check holds the length.

The decision
------------
1. The authored text is the body with CRLF read as LF, every CLOSED HTML
   comment removed (the template's instructions, and the file-size and
   registered-metric notes ``pr_open.py draft`` writes, are not the author's
   prose) and the ends trimmed. Characters, not bytes.
2. At most the kind's :data:`CAPS` characters passes.
3. Over it passes only with a line that opens with ``Long-Body:`` and gives a
   reason of at least :data:`MIN_REASON_WORDS` words of two or more characters
   (``n/a n/a n/a n/a`` is not a reason). The line is read from the authored
   text, so one in a comment, or mid-sentence, does not count.
4. A PR body by an account on :data:`BOT_AUTHOR_LOGINS` passes at any length, on
   one line saying so (#13137, #14763): it cost no agent output tokens, nobody can shorten
   it, and the bot rewrites it on every rebase, a ``Long-Body:`` line with it. Any
   other author, and an empty login, stays capped.

Each cap is a measured 90th percentile rounded up, so few texts need the override.
The PR body's was read over the last 100 merged PRs (about 7700 characters, rounded
up to 8000). The other three, read on 2026-10-31 and rounded up to the next 500:
2691 over 23 verdicts and 2055 over 175 other comments among the newest 300, and
5049 over the newest 100 issues. ``--census N --kind K`` prints the figure again,
so a cap is re-measured, not remembered.

Where each kind is held. A PR body: the ``audit-grep`` step. A verdict: the
pre-post check ``approval_holds.verdict_problems``. An issue body:
``scripts/issue_new.py``, except a ``--templated`` filing, which is no prose. A
dispatched agent's ``gh pr comment``, ``gh issue comment`` and ``gh pr review``:
the PreToolUse guard. A comment's kind is read from its first line (:func:`comment_kind`).

What it cannot see: whether a short text is a good one; a comment or issue a
person or a script posts without one of those doors; ``gh issue edit``, which
rewrites a body that may be long already; a body file the guard cannot resolve,
which it says it did not check.

Exit status: 0 pass, 1 refuse, 3 could not judge (no readable, non-empty body).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from check_docs_impact import could_not_judge

GATE = "pr-body-length"

#: Authored characters allowed in a PR body without an override.
CAP = 8000
#: The same, per kind of prose: each a measured p90, rounded up.
CAPS = {"pr-body": CAP, "review": 3000, "status": 2500, "issue": 5500}
#: What each kind is called, and the shape a refused text is cut to.
KINDS = {
    "pr-body": (
        "PR body",
        "the claim, the proof (commands and results) and links",
    ),
    "review": (
        "review comment",
        "the verdict lines and one line per finding with file:line",
    ),
    "status": ("status comment", "the state, the next step and the link"),
    "issue": (
        "issue body",
        "what fails, for whom and how to tell it is fixed",
    ),
}
MIN_REASON_WORDS = 4
#: Accounts whose PR body carries upstream release notes the account did not
#: write (#11227), and the Renovate account's onboarding body (#14763). The login
#: comes from the API (``--pr-author``), never from the branch name, which a
#: person can choose. ``[bot]`` cannot be registered by a
#: person, and ``app/`` is how ``gh`` spells an app's login.
BOT_AUTHOR_LOGINS: frozenset[str] = frozenset(
    {"dependabot[bot]", "app/dependabot", "app/elastic-renovate-prod"}
)
#: What the template's example line says; pasted unchanged it is refused.
REASON_PLACEHOLDER = "why this change needs a body over the cap"

_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_OVERRIDE_RE = re.compile(
    r"^[ \t]*Long-Body[ \t]*:(?P<reason>.*)$", re.IGNORECASE | re.MULTILINE
)
_WORD_RE = re.compile(r"\w{2,}")
_VERDICT_RE = re.compile(r"Review-Verdict[ \t]*:", re.IGNORECASE)
#: Comments one census page holds: the REST maximum.
_PAGE = 100


def authored_text(body: str) -> str:
    """The body as the author wrote it: CRLF as LF, closed comments removed, trimmed."""
    return _COMMENT_RE.sub("", body.replace("\r\n", "\n")).strip()


def authored_length(body: str) -> int:
    return len(authored_text(body))


def override_reason(text: str) -> str | None:
    """The reason on the first ``Long-Body:`` line of already-authored ``text``, if any."""
    match = _OVERRIDE_RE.search(text)
    return match["reason"].strip() if match else None


def reason_is_enough(reason: str) -> bool:
    if reason.lower().rstrip(". ") == REASON_PLACEHOLDER:
        return False
    return len(_WORD_RE.findall(reason)) >= MIN_REASON_WORDS


def percentile90(values: Sequence[int]) -> int:
    """Nearest-rank 90th percentile."""
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    return ordered[math.ceil(0.9 * len(ordered)) - 1]


def comment_kind(body: str) -> str:
    """``review`` for a comment that opens with a verdict line, else ``status``."""
    return "review" if _VERDICT_RE.match(authored_text(body)) else "status"


def _gh(*args: str) -> object:
    out = subprocess.run(  # noqa: S603  # non-shell argv; `args` holds this module's literals and formatted ints
        ["gh", *args],  # noqa: S607  # `gh` on PATH is deliberate: CI and a developer checkout resolve it differently
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return json.loads(out)


def _rows(found: object) -> list[dict[str, object]]:
    return (
        [row for row in found if isinstance(row, dict)]
        if isinstance(found, list)
        else []
    )


def merged_bodies(count: int) -> list[str]:
    """The bodies of the last ``count`` merged PRs, from ``gh``."""
    found = _gh(
        "pr", "list", "--state", "merged", "--limit", str(count), "--json", "body"
    )
    return [str(row.get("body") or "") for row in _rows(found)]


def issue_bodies(count: int) -> list[str]:
    """The bodies of the last ``count`` issues, from ``gh``."""
    found = _gh(
        "issue", "list", "--state", "all", "--limit", str(count), "--json", "body"
    )
    return [str(row.get("body") or "") for row in _rows(found)]


def comment_bodies(count: int) -> list[str]:
    """The bodies of the comments people wrote among the newest ``count``, from ``gh``.

    Whole pages, never ``--paginate``: the repository holds far more comments
    than a census needs.
    """
    bodies: list[str] = []
    for page in range(1, math.ceil(count / _PAGE) + 1):
        rows = _rows(
            _gh(
                "api",
                "repos/{owner}/{repo}/issues/comments?sort=created&direction=desc"
                f"&per_page={_PAGE}&page={page}",
            )
        )
        for row in rows:
            user = row.get("user")
            if isinstance(user, dict) and user.get("type") == "User":
                bodies.append(str(row.get("body") or ""))
    return bodies


def census_bodies(kind: str, count: int) -> list[str]:
    """The texts of ``kind`` a census of ``count`` reads, from ``gh``."""
    if kind == "pr-body":
        return merged_bodies(count)
    if kind == "issue":
        return issue_bodies(count)
    return [body for body in comment_bodies(count) if comment_kind(body) == kind]


def refusal(body: str, kind: str = "pr-body") -> str | None:
    """Why ``body`` of ``kind`` is over its cap; None when it may be posted."""
    text = authored_text(body)
    length = len(text)
    cap = CAPS[kind]
    if length <= cap:
        return None
    reason = override_reason(text)
    if reason is not None and reason_is_enough(reason):
        return None
    name, shape = KINDS[kind]
    return (
        f"the {name} is {length} characters of authored text; the cap is {cap}. "
        f"Cut it to {shape}, and point at evidence instead of retelling it. For a "
        f"genuinely large change add a line `Long-Body: <reason of at least "
        f"{MIN_REASON_WORDS} words>`"
        + (" (the line present has too thin a reason)" if reason is not None else "")
        + "."
    )


def judge(body: str, kind: str = "pr-body") -> int:
    why = refusal(body, kind)
    if why is None:
        return 0
    sys.stderr.write(f"{GATE}: {why}\n")
    return 1


def main(
    argv: Sequence[str] | None = None,
    *,
    bodies: Callable[[int], list[str]] | None = None,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument(
        "--pr-body-file",
        "--body-file",
        dest="pr_body_file",
        type=Path,
        help="The text to judge: the live PR body, or a text of --kind.",
    )
    parser.add_argument(
        "--kind",
        choices=sorted(CAPS),
        default="pr-body",
        help="Which prose this is, so which cap holds (default: pr-body).",
    )
    parser.add_argument(
        "--pr-author",
        default="",
        help="The PR author's login, from the API; a bot on BOT_AUTHOR_LOGINS passes.",
    )
    parser.add_argument(
        "--census",
        type=int,
        metavar="N",
        help="Print the p90 of authored length over the last N texts of --kind, and exit.",
    )
    args = parser.parse_args(argv)
    if args.census:
        found = (
            bodies(args.census)
            if bodies is not None
            else census_bodies(args.kind, args.census)
        )
        lengths = [authored_length(b) for b in found]
        if not lengths:
            return could_not_judge(GATE, f"no {KINDS[args.kind][0]} was listed")
        cap = CAPS[args.kind]
        over = sum(1 for n in lengths if n > cap)
        print(
            f"{args.kind}-chars-p90={percentile90(lengths)} n={len(lengths)} "
            f"over-cap={over} cap={cap}"
        )
        return 0
    if args.pr_body_file is None:
        parser.error("--pr-body-file is required unless --census is given")
    try:
        body = args.pr_body_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        return could_not_judge(GATE, f"the body file could not be read ({error})")
    if not body.strip():
        return could_not_judge(GATE, "the body is empty, which is not a short body")
    if args.pr_author in BOT_AUTHOR_LOGINS:
        print(f"{GATE}: not capped, {args.pr_author} writes its own body (#13137)")
        return 0
    return judge(body, args.kind)


if __name__ == "__main__":
    sys.exit(main())
