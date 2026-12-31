#!/usr/bin/env python3
"""A change may not take a docs page off the ruled page shape (#10389, #10490).

The maintainer's direction on #10389 (2026-10-04): the docs must not drift from
the ruled guidance (CONTRIBUTING.md -> "How the docs are structured", one primary
audience per page, D92; concise pages that present the topic first, #10387).
This gate holds three items of that issue on every page under ``docs/si/``,
``docs/retailer/`` and ``docs/internals/``:

C. **Opening block.** A chapter (``docs/<audience>/<slug>.md``, not an appendix
   or a reference page) opens, between its title and its first section heading,
   with four labelled lines, in this order::

       **What it is for:** ...
       **Who reads it:** ... (and when)
       **What you can do after it:** ...
       **What it does not cover:** ...

   The four together hold at most ``OPENING_WORD_CEILING`` words.

D. **An appendix names its parent.** A page under ``<audience>/appendix/`` links,
   in its opening (the lines after its title, up to its first section heading and
   at most ``HEAD_LINES`` lines), to a chapter of its own audience, and that
   chapter links back to it. That an appendix is linked from a chapter at all,
   and not only from another appendix, is rule 6 of
   ``.github/scripts/check_docs_index.py``.

E. **One audience per page.** Every page carries exactly one line
   ``<!-- audience: <name> -->``, outside a fence, whose single value is the
   name of its directory (``si``, ``retailer`` or ``internals``). A comment, so
   the reader sees nothing and neither renderer changes. And **copied passages**
   are counted: a sentence of ``COPIED_MIN_WORDS`` or more words, read from the
   prose (not fences, tables, headings or comments), that appears on two or more
   pages, compared without case. A page may link to another audience's page; it
   should not repeat it.

The judging
-----------
The violations are a set that must not grow, judged against the merge base of
``--base`` (default ``HEAD``) with nothing committed to a record
(Docs: gate-contract, sections 2 and 3, #10490). A violation is a page
lacking a rule (``no_opening_block``, ``no_audience_line``, ``no_parent_link``),
a malformed audience line, or a copied sentence:

* each page of the working tree is measured, and so is the merge base's tree,
  with a page renamed since then under its new name when git reports the rename
  and it keeps its audience and its kind (chapter, appendix or reference). A
  page with no copy there is new and holds every rule from the start;
* both rulebooks judge both trees: this copy, and the merge base's own copy of
  this file, called by ``ENTRY_POINT``. A violation either rulebook finds at
  head and not at the merge base is refused, so a rule loosened and used in the
  same change is refused by the base's copy, and a tightened rule is green on its
  own change;
* a page that comes to comply owes nothing: the merge base is the record;
* a base copy that cannot load or run leaves this rulebook alone, and the run
  says so and prints each side's own count. A merge base without this file
  passes as ``not-in-force-at-base`` (section 2, item 5).

A violation the merge base already had is a census count, never a red:
``--list`` prints the tree's.

Exit status: 0 pass, 1 refused, 2 a page cannot be read, 3 the merge base cannot
be read, never a pass.

What it cannot judge: whether the four lines say anything true or useful,
whether an appendix's content belongs in an appendix, and a passage repeated in
other words. Those stay review judgements (Docs: docs-decision-records).
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import base_set_cache  # noqa: E402  # the same
from git_at_merge_base import (  # noqa: E402  # the sibling module, found through the path line above
    CouldNotJudge,
    CouldNotLoad,
    base_entry,
    git,
    gone_from,
    holds,
    merge_base,
    renamed_from,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SELF = "scripts/check_docs_page_structure.py"
#: What the merge base's copy of this file is called by (Docs: gate-contract, section 3).
ENTRY_POINT = "violations"
NOT_IN_FORCE = "not-in-force-at-base"
#: Said of a page the merge base does not hold.
NEW_PAGE = (
    "a new page holds every rule from the start; a page renamed and rewritten past "
    "git's similarity, or moved to another audience or kind, reads as new"
)
AUDIENCES = ("si", "retailer", "internals")

OPENING_LABELS = (
    "What it is for:",
    "Who reads it:",
    "What you can do after it:",
    "What it does not cover:",
)
#: The four labelled lines together, in words: an opening, not a first section.
OPENING_WORD_CEILING = 120
#: How far past the title a page's opening reaches when no section heading ends it.
HEAD_LINES = 20
#: A sentence this long, on two pages, is a copied passage (#10389 item E).
COPIED_MIN_WORDS = 20
#: How many copied sentences one refusal names.
SHOW = 10

#: The rules a page can lack, each a violation ``"<page> <rule>"``.
NO_OPENING = "no_opening_block"
NO_AUDIENCE = "no_audience_line"
NO_PARENT = "no_parent_link"
LISTS = (NO_OPENING, NO_AUDIENCE, NO_PARENT)
MALFORMED = "malformed_audience_line"
#: A copied sentence's violation is this prefix and its case-folded text.
COPIED = "copied: "

_FENCE = re.compile(r"^\s*(```|~~~)")
_HEADING = re.compile(r"^#{1,6}\s")
_AUDIENCE_LINE = re.compile(r"^\s*<!--\s*audience:(?P<value>.*?)-->\s*$", re.IGNORECASE)
_SINGLE_VALUE = re.compile(r"^[a-z]+$")
_LABEL_LINE = re.compile(r"^\*\*(?P<label>[^*]+)\*\*")
_PARENT_LINK = re.compile(r"\]\(\.\./(?P<slug>[a-z0-9-]+\.md)(?:#[^)\s]*)?\)")
_INLINE_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_LIST_MARKER = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


@dataclass
class Measure:
    """What the tree holds, per rule."""

    lacking: dict[str, dict[str, str]] = field(
        default_factory=lambda: {key: {} for key in LISTS}
    )
    #: A page whose audience line is there but wrong -> why.
    malformed: dict[str, str] = field(default_factory=dict)
    #: A sentence of COPIED_MIN_WORDS or more -> the pages it appears on.
    sentences: dict[str, set[str]] = field(default_factory=dict)
    #: A sentence's key (case-folded, so a copy in other case still counts) -> its first spelling.
    shown: dict[str, str] = field(default_factory=dict)

    @property
    def copied(self) -> dict[str, set[str]]:
        return {s: pages for s, pages in self.sentences.items() if len(pages) > 1}


def _kind(rel: str) -> str | None:
    """'' for a chapter, 'appendix' or 'reference', None elsewhere; ``rel`` is docs-relative."""
    parts = rel.split("/")
    if len(parts) == 2:
        return ""
    if len(parts) == 3 and parts[1] in ("appendix", "reference"):
        return parts[1]
    return None


def _unfenced(lines: list[str]) -> list[tuple[int, str]]:
    """The lines outside fenced code, with their 0-based index."""
    out: list[tuple[int, str]] = []
    inside = False
    for index, line in enumerate(lines):
        if _FENCE.match(line):
            inside = not inside
            continue
        if not inside:
            out.append((index, line))
    return out


def head(lines: list[str]) -> list[str]:
    """The page's opening: the lines after its title, up to the next heading or HEAD_LINES."""
    body = _unfenced(lines)
    start = next((i for i, (_, line) in enumerate(body) if _HEADING.match(line)), -1)
    out: list[str] = []
    for _, line in body[start + 1 : start + 1 + HEAD_LINES]:
        if _HEADING.match(line):
            break
        out.append(line)
    return out


def opening_problem(lines: list[str]) -> str | None:
    """Why a chapter's opening block does not comply, or None."""
    opening = head(lines)
    found: list[tuple[str, int]] = []
    for index, line in enumerate(opening):
        match = _LABEL_LINE.match(line)
        if match and match.group("label").strip() in OPENING_LABELS:
            found.append((match.group("label").strip(), index))
    labels = [label for label, _ in found]
    if not labels:
        return (
            "no opening block (" + ", ".join(f"**{x}**" for x in OPENING_LABELS) + ")"
        )
    if labels != list(OPENING_LABELS):
        missing = [x for x in OPENING_LABELS if x not in labels]
        what = (
            f"lacks {', '.join(missing)}" if missing else "repeats or reorders a label"
        )
        return f"the opening block {what}; it holds {', '.join(labels)}"
    end = found[-1][1]
    while end + 1 < len(opening) and opening[end + 1].strip():
        end += 1
    words = sum(len(line.split()) for line in opening[found[0][1] : end + 1])
    if words > OPENING_WORD_CEILING:
        return f"the opening block holds {words} words, over {OPENING_WORD_CEILING}"
    return None


def audience_problem(lines: list[str], audience: str) -> tuple[str | None, bool]:
    """(why the audience line does not comply, whether that is malformed rather than absent)."""
    values = [
        match.group("value").strip()
        for _, line in _unfenced(lines)
        if (match := _AUDIENCE_LINE.match(line))
    ]
    if not values:
        return f"no `<!-- audience: {audience} -->` line", False
    if len(values) > 1:
        return f"{len(values)} audience lines; a page has one", True
    value = values[0]
    if not _SINGLE_VALUE.match(value):
        return (
            f"audience `{value}` is not a single value; a page has one primary audience",
            True,
        )
    if value != audience:
        return f"audience `{value}` does not match its directory `{audience}`", True
    return None, False


def parent_problem(rel: str, lines: list[str], chapters: dict[str, str]) -> str | None:
    """Why an appendix's opening does not name a parent that links back, or None.

    ``chapters`` maps a chapter's file name in the appendix's audience to its text."""
    name = rel.rpartition("/")[2]
    back = re.compile(
        r"(?<![0-9A-Za-z_-])appendix/" + re.escape(name) + r"(?![0-9A-Za-z_-])"
    )
    named = [
        m.group("slug") for line in head(lines) for m in _PARENT_LINK.finditer(line)
    ]
    parents = [slug for slug in named if slug in chapters]
    if not parents:
        return "its opening links to no chapter of its audience (`../<chapter>.md`)"
    if not any(back.search(chapters[slug]) for slug in parents):
        return f"its opening names {', '.join(sorted(set(parents)))}, which does not link to it"
    return None


def prose_sentences(text: str) -> Iterable[str]:
    """The sentences of a page's prose, whitespace collapsed and link targets dropped."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    paragraph: list[str] = []
    paragraphs: list[str] = []
    for _, line in _unfenced(text.splitlines()):
        stripped = re.sub(r"^(?:\s*>)+", "", line).strip()
        if not stripped or _HEADING.match(stripped) or stripped.startswith("|"):
            paragraphs.append(" ".join(paragraph))
            paragraph = []
            continue
        if _LIST_MARKER.match(stripped):
            paragraphs.append(" ".join(paragraph))
            paragraph = [_LIST_MARKER.sub("", stripped)]
            continue
        paragraph.append(stripped)
    paragraphs.append(" ".join(paragraph))
    for block in paragraphs:
        for sentence in _SENTENCE_END.split(_INLINE_LINK.sub(r"\1", block)):
            yield " ".join(sentence.split())


def pages(texts: dict[str, str]) -> list[str]:
    """The audience pages among ``texts`` (repo-relative paths), sorted."""
    return sorted(
        rel
        for rel in texts
        if rel.endswith(".md")
        and rel.split("/")[0] == "docs"
        and rel.split("/")[1] in AUDIENCES
        and _kind(rel.partition("/")[2]) is not None
    )


def measure(texts: dict[str, str]) -> Measure:
    """Judge every audience page in ``texts`` (repo-relative path -> text)."""
    result = Measure()
    found = pages(texts)
    for rel in found:
        audience = rel.split("/")[1]
        kind = _kind(rel.partition("/")[2])
        lines = texts[rel].splitlines()
        if kind == "":
            why = opening_problem(lines)
            if why:
                result.lacking[NO_OPENING][rel] = why
        why, malformed = audience_problem(lines, audience)
        if why and malformed:
            result.malformed[rel] = why
        elif why:
            result.lacking[NO_AUDIENCE][rel] = why
        if kind == "appendix":
            chapters = {
                other.rpartition("/")[2]: texts[other]
                for other in found
                if other.split("/")[1] == audience
                and _kind(other.partition("/")[2]) == ""
            }
            why = parent_problem(rel, lines, chapters)
            if why:
                result.lacking[NO_PARENT][rel] = why
        for sentence in prose_sentences(texts[rel]):
            if len(sentence.split()) >= COPIED_MIN_WORDS:
                key = sentence.casefold()
                result.sentences.setdefault(key, set()).add(rel)
                result.shown.setdefault(key, sentence)
    return result


def tree_texts(root: Path) -> dict[str, str]:
    """Every audience page on disk under ``root``, repo-relative."""
    texts: dict[str, str] = {}
    for audience in AUDIENCES:
        for path in (root / "docs" / audience).rglob("*.md"):
            texts[path.relative_to(root).as_posix()] = path.read_text(encoding="utf-8")
    return texts


def violations(texts: dict[str, str]) -> list[str]:
    """Every violation in ``texts`` (repo-relative page -> text) by this rulebook:
    ``"<page> <rule>"`` for a rule the page lacks or its malformed audience line,
    and ``COPIED`` plus the case-folded sentence for each copied passage, so the
    set difference of two trees is what a change adds.

    The entry point the merge base's copy is called by (``ENTRY_POINT``): keep its
    signature, or a base copy's call fails and the gate judges by one rulebook."""
    measured = measure(texts)
    found = [f"{rel} {key}" for key in LISTS for rel in measured.lacking[key]]
    found += [f"{rel} {MALFORMED}" for rel in measured.malformed]
    found += [COPIED + sentence for sentence in measured.copied]
    return sorted(found)


def _shape(rel: str) -> tuple[str, str | None]:
    """A page's audience and kind: a rename that keeps both keeps its rules."""
    return rel.split("/")[1], _kind(rel.split("/", 1)[1])


def base_texts(
    root: Path,
    rev: str,
    names: Iterable[str],
    sets: base_set_cache.BaseSets | None = None,
) -> dict[str, str]:
    """The pages ``rev`` holds, read out of ``rev``. A page git reports renamed to one
    of ``names`` with its audience and kind kept is keyed by its new name; every
    other page by the name it had there, so a page deleted since still counts (an
    appendix's parent, one copy of a sentence). ``sets`` keeps them
    (``--base-set-cache``)."""
    followed = {
        new: old
        for new, old in renamed_from(root, rev, "docs").items()
        if _shape(new) == _shape(old)
    }
    at = {rel: followed.get(rel, rel) for rel in names}
    gone = set(followed.values())
    at |= {
        rel: rel
        for rel in pages(dict.fromkeys(gone_from(root, rev, "docs")))
        if rel not in gone
    }

    def read() -> dict[str, str]:
        return {
            rel: git(root, "show", f"{rev}:{old}").decode("utf-8", errors="replace")
            for rel, old in sorted(at.items())
            if holds(root, rev, old)
        }

    return (sets or base_set_cache.BaseSets()).get("texts", read, inputs=at)


def _sentence(measured: Measure, key: str) -> str:
    """One copied sentence as a refusal names it: its pages and first twelve words."""
    shown = " ".join(measured.shown[key].split()[:12])
    return f'  {", ".join(sorted(measured.copied[key]))}: "{shown} ..."'


def refusals(
    measured: Measure, base: dict[str, str], grown: set[str], ours: set[str]
) -> list[str]:
    """One refusal per violation in ``grown``, said by this rulebook's measure.

    ``ours`` is what this rulebook alone finds new: a violation only the merge
    base's rulebook finds is a loosened rule, and this rulebook has no reason to name."""
    problems: list[str] = []
    loosened = sorted(grown - ours)
    for violation in sorted(v for v in ours if not v.startswith(COPIED)):
        rel, key = violation.rsplit(" ", 1)
        why = (
            measured.malformed[rel] if key == MALFORMED else measured.lacking[key][rel]
        )
        new = "" if rel in base else f" ({NEW_PAGE})"
        problems.append(f"{rel}: {why} [{key}]{new}")
    copied = sorted(v.removeprefix(COPIED) for v in ours if v.startswith(COPIED))
    if copied:
        problems.append(
            f"{len(copied)} new copied passages (a sentence of {COPIED_MIN_WORDS}+ words "
            "on two pages); link to one page instead of repeating it:"
        )
        problems += [_sentence(measured, key) for key in copied[:SHOW]]
    for violation in loosened:
        problems.append(
            f"{' '.join(violation.split()[:14])}: only the merge base's rulebook finds it: this change "
            "loosens the rule and uses the loosening, which waits for a later change"
        )
    return problems


def judge(root: Path, rev: str, cache: Path | None = None) -> list[str]:
    """Every refusal of the working tree against ``rev``, a resolved merge base, by both rulebooks.

    ``cache`` keeps the texts and violations of ``rev`` (``--base-set-cache``)."""
    sets = base_set_cache.BaseSets.at(cache, root, rev, SELF, [SELF])
    head = tree_texts(root)
    base = base_texts(root, rev, head, sets)
    mine_head = violations(head)
    mine_base = sets.get("violations", lambda: violations(base), inputs=base)
    ours = set(mine_head) - set(mine_base)
    print(
        f"docs page structure: this rulebook counts {len(mine_head)} at head, "
        f"{len(mine_base)} at the merge base"
    )
    theirs: set[str] = set()
    try:
        entry = base_entry(root, rev, SELF, ENTRY_POINT, __file__)
        at_head = entry(head)
        at_base = sets.get(
            "violations-by-base-rulebook", lambda: entry(base), inputs=base
        )
        theirs = set(at_head) - set(at_base)
        print(
            f"docs page structure: the merge base's rulebook counts {len(at_head)} at head, "
            f"{len(at_base)} at the merge base"
        )
    except CouldNotLoad as error:
        print(f"docs page structure: judged by this rulebook alone: {error}")
    return refusals(measure(head), base, ours | theirs, ours)


def census(texts: dict[str, str]) -> list[str]:
    """Every violation the tree holds, one line each, as ``--list`` prints them."""
    measured = measure(texts)
    lines = [
        f"{rel}: {why} [{key}]"
        for key in LISTS
        for rel, why in sorted(measured.lacking[key].items())
    ]
    lines += [
        f"{rel}: {why} [{MALFORMED}]" for rel, why in sorted(measured.malformed.items())
    ]
    lines += [_sentence(measured, key).strip() for key in sorted(measured.copied)]
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument(
        "--base",
        default="HEAD",
        help="judge the working tree against the merge base of REV and HEAD (default HEAD)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print every violation the tree holds and exit 0",
    )
    base_set_cache.add_argument(parser)
    args = parser.parse_args(argv)
    root: Path = args.root
    try:
        if args.list:
            lines = census(tree_texts(root))
            print("\n".join([*lines, f"docs page structure: census {len(lines)}"]))
            return 0
        rev = merge_base(root, args.base)
        if not holds(root, rev, SELF):
            print(
                f"docs page structure: {NOT_IN_FORCE}: {rev[:12]} does not hold {SELF}"
            )
            return 0
        problems = judge(root, rev, args.base_set_cache)
    except CouldNotJudge as error:
        print(
            f"docs page structure: could not judge: {error}. To fix: fetch the base "
            "(git fetch origin main) or name one that exists.",
            file=sys.stderr,
        )
        return 3
    except (OSError, UnicodeDecodeError) as error:
        print(f"check_docs_page_structure: {error}", file=sys.stderr)
        return 2
    if problems:
        print("docs page structure (#10389): refused", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        print(
            "  The rules: contributing/docs-and-decision-records.md -> 'How the docs are structured'.",
            file=sys.stderr,
        )
        return 1
    print(
        "docs page structure: ok: no page took on a violation the merge base did not have"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
