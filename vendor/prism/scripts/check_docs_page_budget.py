#!/usr/bin/env python3
"""Hold every docs chapter to a word ceiling and an appendix-shaped budget (#10389 A, B).

Rule 1 of "How the docs are structured" (Docs: docs-decision-records):
a chapter's main text holds what its reader needs to understand how the thing
works, and what is useful only occasionally (code samples, decision records and
design history, measurement tables, migration runbooks) goes to its appendix.
Whether a reader needs a passage is a review judgement. Its symptoms can be
counted, and this gate counts five of them on every chapter
(``docs/<audience>/<slug>.md`` under ``docs/si/``, ``docs/retailer/`` and
``docs/internals/``; an appendix or a reference page is not measured, so moving
text there lowers the numbers):

``words``     prose words: tokens holding a letter or a digit, on lines outside
              fences, table rows and HTML comments (headings included);
``fenced``    lines inside code fences, the fence lines excluded;
``longest``   lines in the longest single fenced block;
``rows``      table rows: lines that open with a pipe, the delimiter row excluded;
``headings``  section headings whose title names an appendix topic
              (``APPENDIX_TOPIC``: a decision, history, rationale, migration,
              measurement or benchmark).

Each number has a ``Budget``: a ceiling, and an allowance for a chapter already
over it. The merge base is the record, as in ``scripts/check_file_size.py``
(Docs: file-size-budget, #10271): no per-page number is checked in, so
two docs changes never conflict on a record line. For each chapter and number:

* at or under the ceiling: passes;
* over it, and at or under it at the merge base (a new chapter counts as zero):
  refused, the change pushed it across;
* over it at the merge base too: refused if it grew by more than the allowance.

A rename (``git diff -M`` from the merge base) is the same chapter, judged from
its old name. A page that was not a chapter at the merge base (an appendix moved
up) is a new chapter. The way out of a refusal is the chapter's appendix, or a
split.

Both rulebooks judge (Docs: gate-contract, section 3): this copy, and
the merge base's own copy of this file, called by ``ENTRY_POINT`` on the same
texts. So a ceiling raised and used in the same change is refused by the base's
copy. A base copy that cannot load or run leaves this rulebook alone, and says
so. A merge base without this file passes as ``not-in-force-at-base``: a new
rule binds only a change whose merge base holds it (section 2, item 5).

Exit status: 0 pass, 1 refused, 3 could not judge (a merge base that cannot be
read). ``--report`` prints each chapter over a ceiling, largest first, and needs
no base: it is the worklist for splitting pages.

What it cannot judge: whether a passage belongs in the main text (a paragraph
traded for another of the same length moves nothing), a table written without
leading pipes, an appendix topic under a heading ``APPENDIX_TOPIC`` does not
match, and a second long block on a chapter whose longest block is already
longer. A chapter over a ceiling may also creep by its allowance on every change.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_docs_page_structure import (  # noqa: E402  # the sibling module, found through the path line above
    pages,
    tree_texts,
)
from git_at_merge_base import (  # noqa: E402  # the sibling module, found through the path line above
    CouldNotJudge,
    CouldNotLoad,
    base_entry,
    git,
    holds,
    merge_base,
    renamed_from,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SELF = "scripts/check_docs_page_budget.py"
#: What the merge base's copy of this file is called by (Docs: gate-contract, section 3).
ENTRY_POINT = "judge"
NOT_IN_FORCE = "not-in-force-at-base"


@dataclass(frozen=True)
class Budget:
    """A number's ceiling, and how far a chapter already over it may grow in one change."""

    ceiling: int
    allowance: int


#: Chosen from main at 31c3e5e7c (65 chapters) and a replay of its last 300
#: first-parent commits, 163 of which touched a chapter (#10389).
BUDGET: dict[str, Budget] = {
    "words": Budget(5000, 500),
    "fenced": Budget(150, 10),
    "longest": Budget(30, 0),
    "rows": Budget(150, 10),
    "headings": Budget(2, 0),
}

#: What each number counts, as a refusal names it.
WHAT: dict[str, str] = {
    "words": "prose words",
    "fenced": "fenced code lines",
    "longest": "lines in the longest fenced block",
    "rows": "table rows",
    "headings": "decision, history, migration or measurement headings",
}

APPENDIX_TOPIC = re.compile(
    r"\b(?:decisions?|history|historical|rationale|migrations?|migrating"
    r"|measured|measurements?|benchmarks?|why we)\b",
    re.IGNORECASE,
)

_FENCE = re.compile(r"^\s*(```|~~~)")
_SECTION = re.compile(r"^#{2,6}\s+(?P<title>.*)$")
_DELIMITER_ROW = re.compile(r"^\|?[\s:|-]+$")
_WORD = re.compile(r"[0-9A-Za-z]")
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)


def shape(text: str) -> dict[str, int]:
    """The five numbers of one page's text."""
    out = dict.fromkeys(BUDGET, 0)
    inside = False
    block = 0
    for line in _COMMENT.sub("", text).splitlines():
        if _FENCE.match(line):
            out["longest"] = max(out["longest"], block)
            inside = not inside
            block = 0
            continue
        if inside:
            out["fenced"] += 1
            block += 1
            continue
        stripped = line.strip()
        if stripped.startswith("|"):
            out["rows"] += not _DELIMITER_ROW.match(stripped)
            continue
        section = _SECTION.match(stripped)
        if section and APPENDIX_TOPIC.search(section.group("title")):
            out["headings"] += 1
        out["words"] += sum(1 for token in stripped.split() if _WORD.search(token))
    out["longest"] = max(out["longest"], block)
    return out


def chapters(texts: dict[str, str]) -> list[str]:
    """The chapters among ``texts``: an audience page directly under its directory."""
    return [rel for rel in pages(texts) if rel.count("/") == 2]


def judge(head: dict[str, str], base: dict[str, str]) -> list[str]:
    """Every refusal of ``head`` (chapter -> text) against ``base`` (the same chapter
    -> its text at the merge base, absent for a new chapter), by this rulebook.

    The entry point the merge base's copy is called by (``ENTRY_POINT``): keep its
    signature, or a base copy's call fails and the gate judges by one rulebook."""
    problems: list[str] = []
    for rel in sorted(head):
        now_numbers = shape(head[rel])
        before = shape(base[rel]) if rel in base else None
        for number, budget in BUDGET.items():
            now = now_numbers[number]
            was = before[number] if before else 0
            if now <= budget.ceiling:
                continue
            what = f"{rel}: {number} {now} ({WHAT[number]})"
            if was <= budget.ceiling:
                how = "a new chapter" if before is None else f"was {was}"
                problems.append(f"{what}, over the ceiling of {budget.ceiling}; {how}")
            elif now - was > budget.allowance:
                problems.append(
                    f"{rel}: {number} grew by {now - was} to {now} ({WHAT[number]}), over the "
                    f"allowance of {budget.allowance} for a chapter over the ceiling of {budget.ceiling}"
                )
    return problems


def base_texts(root: Path, rev: str, names: list[str]) -> dict[str, str]:
    """Each of ``names`` as ``rev`` holds it, under the name it had there, if it was a chapter."""
    renamed = renamed_from(root, rev, "docs")
    out: dict[str, str] = {}
    for rel in names:
        old = renamed.get(rel, rel)
        if chapters({old: ""}) and holds(root, rev, old):
            out[rel] = git(root, "show", f"{rev}:{old}").decode(
                "utf-8", errors="replace"
            )
    return out


def report(texts: dict[str, str]) -> list[str]:
    """One line per chapter over a ceiling, most words first."""
    head = {rel: shape(texts[rel]) for rel in chapters(texts)}
    over = [
        rel
        for rel, numbers in head.items()
        if any(numbers[n] > budget.ceiling for n, budget in BUDGET.items())
    ]
    return [
        f"{rel} " + " ".join(f"{n}={head[rel][n]}" for n in BUDGET)
        for rel in sorted(over, key=lambda rel: (-head[rel]["words"], rel))
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument(
        "--base", help="judge each chapter against the merge base with REV"
    )
    parser.add_argument(
        "--at-commit",
        action="store_true",
        help="skip, exit 0, when the base cannot be read (CI's shallow pre-commit job)",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="list each chapter over a ceiling; judge nothing",
    )
    args = parser.parse_args(argv)
    if not args.base and not args.report:
        parser.error("give --base REV to judge, or --report to list")
    root: Path = args.root
    texts = tree_texts(root)
    if args.report:
        ceilings = " ".join(f"{n}>{b.ceiling}" for n, b in BUDGET.items())
        print(f"chapters over a ceiling ({ceilings}):")
        for line in report(texts):
            print(f"  {line}")
        return 0
    head = {rel: texts[rel] for rel in chapters(texts)}
    try:
        rev = merge_base(root, args.base)
        if not holds(root, rev, SELF):
            print(f"docs page budget: {NOT_IN_FORCE}: {rev[:12]} does not hold {SELF}")
            return 0
        base = base_texts(root, rev, sorted(head))
    except CouldNotJudge as error:
        if args.at_commit:
            print(f"docs page budget: skipped at commit: {error}")
            return 0
        print(f"docs page budget: could not judge: {error}", file=sys.stderr)
        return 3
    problems = judge(head, base)
    try:
        theirs = base_entry(root, rev, SELF, ENTRY_POINT, __file__)(head, base)
        problems += [p for p in theirs if p not in problems]
    except CouldNotLoad as error:
        print(f"docs page budget: judged by this rulebook alone: {error}")
    if problems:
        print("docs page budget (#10389): refused", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        print(
            "  Move what a reader needs only occasionally to the chapter's appendix, or split it:"
            " contributing/docs-and-decision-records.md -> 'How the docs are structured', rule 1.",
            file=sys.stderr,
        )
        return 1
    print(f"docs page budget: ok ({len(head)} chapters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
