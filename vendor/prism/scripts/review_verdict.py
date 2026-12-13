#!/usr/bin/env python3
"""The one review-verdict grammar, and the one module that reads and writes it.

    python3 scripts/review_verdict.py ARM <full head sha> <tier> [--approved-at <main sha>]

A verdict is a pull-request comment whose opening block is::

    Review-Verdict: ARM|FIX|BLOCK
    Reviewed-Head: <full 40-character sha of the head reviewed>
    Tier: <a tier of scripts/review_rules_map.json: data ... production-runtime>
    Approved-At: <main sha the approval was made against>   (an ARM only)

``*``, backticks, ``#``, ``_``, ``-`` and spaces before a line are ignored, so a
bold heading reads. The block is the comment's first non-empty lines and ends at
the first line that is not one of the four fields, so a verdict below prose, or
quoted with ``>``, is none. One retired ``Verdict: <word> at <sha>`` line may sit
above the block; alone it is no verdict. :func:`newest` picks the verdict that
decides. Every reader of a verdict imports this module, and run as a script it
prints :func:`format`, the text the reviewer posts.
Docs: review-verdict-check
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

KINDS = ("ARM", "FIX", "BLOCK")
FULL_SHA = re.compile(r"[0-9a-fA-F]{40}")
_FIELD = re.compile(
    r"^(Review-Verdict|Reviewed-Head|Tier|Approved-At)\s*:\s*(\S+)", re.IGNORECASE
)
# The retired first line, allowed once above the block while briefs still ask for it.
_RETIRED = re.compile(r"^Verdict\s*:\s*\S+\s+at\s+[0-9a-fA-F]{7,40}\b", re.IGNORECASE)
# No ``>``: a quoted block is someone repeating a verdict, not posting one.
_STRIP = re.compile(r"[*`#_ -]*")


@dataclass(frozen=True)
class Verdict:
    kind: str | None
    head: str | None
    tier: str | None


def _opening_block(body: str) -> list[re.Match[str]]:
    """The field lines of the comment's opening block, ``[]`` when it opens otherwise."""
    # Skip a line blank before stripping, not one blank after it: a bare ``` fence is prose.
    lines = [_STRIP.sub("", raw, count=1) for raw in body.splitlines() if raw.strip()]
    if lines and _RETIRED.match(lines[0]):
        lines = lines[1:]
    block: list[re.Match[str]] = []
    for line in lines:
        matched = _FIELD.match(line)
        if not matched:
            break
        block.append(matched)
    return block if block and block[0].group(1).lower() == "review-verdict" else []


def parse(body: str) -> Verdict | None:
    """The three fields of the comment's opening verdict block, or ``None``."""
    found: dict[str, str] = {}
    for matched in _opening_block(body):
        found.setdefault(matched.group(1).lower(), matched.group(2).strip("*`"))
    if "review-verdict" not in found:
        return None
    head = found.get("reviewed-head")
    kind = found["review-verdict"].upper()
    return Verdict(
        kind if kind in KINDS else None,
        head.lower() if head and FULL_SHA.fullmatch(head) else None,
        found.get("tier"),
    )


def is_bot(login: str) -> bool:
    """A login whose comment is never a verdict: GitHub Actions, an app, or none."""
    return not login or login == "github-actions" or login.endswith("[bot]")


def newest(entries: Sequence[Mapping[str, str]], head: str) -> Verdict | None:
    """The newest verdict by a non-bot author; ``entries`` carry body, created_at, login.

    Once a verdict names the PR's ``head``, a verdict naming another sha is out of
    the running, so a late verdict on an older head does not outrank one at the
    head. A verdict at no readable head stays in.
    """
    parsed = [
        (entry["created_at"], n, verdict)
        for n, entry in enumerate(entries)
        if not is_bot(entry["login"]) and (verdict := parse(entry["body"]))
    ]
    if any(item[2].head == head.lower() for item in parsed):
        parsed = [item for item in parsed if item[2].head in (head.lower(), None)]
    return max(parsed, key=lambda item: item[:2])[2] if parsed else None


def format(kind: str, head: str, tier: str, approved_at: str | None = None) -> str:  # noqa: A001  # the name every caller imports
    """The verdict lines :func:`parse` reads back as ``(kind, head, tier)``.

    Raises ``ValueError`` for a kind not in :data:`KINDS`, a head that is not a
    full sha, or a tier :func:`parse` would not read back whole.
    """
    lines = [f"Review-Verdict: {kind}", f"Reviewed-Head: {head}", f"Tier: {tier}"]
    if approved_at is not None:
        lines.append(f"Approved-At: {approved_at}")
    text = "\n".join(lines) + "\n"
    if parse(text) != Verdict(kind, head.lower(), tier):
        raise ValueError(
            f"no verdict reads back from kind={kind!r} head={head!r} tier={tier!r}: "
            f"the kind is one of {'|'.join(KINDS)}, the head a full 40-character sha, "
            "the tier one word"
        )
    return text


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("kind", choices=KINDS)
    parser.add_argument("head", help="the full 40-character sha of the head reviewed")
    parser.add_argument("tier", help="the tier review_rules_for.py --pr <N> printed")
    parser.add_argument("--approved-at", help="`git rev-parse origin/main` (an ARM)")
    args = parser.parse_args(argv)
    try:
        sys.stdout.write(format(args.kind, args.head, args.tier, args.approved_at))
    except ValueError as error:
        print(f"REVIEW_VERDICT refused: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
