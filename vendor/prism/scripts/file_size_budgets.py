"""The byte budgets of the rulebook's hub and of the default load (#10104).

``scripts/check_file_size.py`` reads the numbers from ``scripts/file_size_cap.txt``
and owns the verdict; this module measures. The rule and the data behind each
number: Docs: file-size-budget.

* ``hub-section-bytes <n>`` is one budget for each ``##`` section of the hub, the
  text above the first one included. A section over n that gained anything but
  pointer lines is refused. It is a single number, as no per-file number is kept
  (#10271).
* A pointer line (:func:`is_pointer_line`) is what the hub is for, so an addition
  of nothing else passes ``hub-bytes``, up to ``hub-ceiling-bytes``.
* ``default-load-bytes <n>`` is the ceiling on what every agent is pointed at
  before its task: ``CLAUDE.md``, the hub, and the review map's ``core`` sections
  outside the hub. A total over n is refused whether or not this change grew it:
  main is held under n, so a change that is over it put it there.
* ``core-bytes <n>`` budgets the rules of the ``core`` delivery class, hub sections
  included, so moving a rule into core costs another rule's space
  (Docs: rule-delivery). It is held as the default load is.

``MEMORY.md`` is a host file outside the tree, so the total a host prints names it
and no verdict reads it, which would differ from CI's; ``scripts/host_token_watch.py``
holds it down.
"""

from __future__ import annotations

import contextlib
import re
from collections import Counter
from pathlib import Path

import review_rules_for as rules_for
from working_tree_subject import read_bytes_if_present

HUB = rules_for.HUB
#: The file every session loads before its first message; held to a byte cap (#10596).
CLAUDE_MD = "CLAUDE.md"
HUB_SECTION_CAP_TARGET = "hub-section-bytes"
DEFAULT_LOAD_CAP_TARGET = "default-load-bytes"
CORE_CAP_TARGET = "core-bytes"
#: Where a host keeps each checkout's memory index, under the home directory.
MEMORY_INDEXES = ".claude/projects/*/memory/MEMORY.md"
FENCE_RE = re.compile(r"^\s*(?:```|~~~)")
#: A link into the rulebook's topic files, the mark of a hub pointer line.
_TOPIC_LINK_RE = re.compile(r"\]\(contributing/[^)\s]*\)")
#: The most a pointer line holds. Of the hub's 62 table rows and list items that
#: name a topic file, nine in ten are under 282 bytes.
HUB_POINTER_LINE_BYTES = 400


def hub_sections(text: str) -> dict[str, str]:
    """``{heading line: section text}`` of the hub; ``""`` keys the text above the
    first ``##``. A ``##`` line inside a fence is code, not a heading."""
    sections: dict[str, str] = {}
    current, fenced = "", False
    for line in text.splitlines(keepends=True):
        if FENCE_RE.match(line):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            current = line.strip()
        sections[current] = sections.get(current, "") + line
    return sections


def is_pointer_line(line: str) -> bool:
    """Whether a hub line holds no rule text of its own: blank, a heading, or a
    short line that links into a topic file (#10104)."""
    if not line.strip() or line.startswith("## "):
        return True
    fits = len(line.encode()) <= HUB_POINTER_LINE_BYTES
    return fits and _TOPIC_LINK_RE.search(line) is not None


def added_lines(before: str, now: str) -> Counter[str]:
    """The hub's lines the change added, a line moved within the hub not among them."""
    return Counter(now.splitlines()) - Counter(before.splitlines())


def hub_section_refusals(cap: int | None, before: str, now: str) -> list[str]:
    """Why each hub section is refused: over the budget and gained more than pointers."""
    if cap is None:
        return []
    added = added_lines(before, now)
    was = hub_sections(before)
    refusals: list[str] = []
    for heading, text in hub_sections(now).items():
        size = len(text.encode())
        old = was.get(heading)
        if size <= cap or (old is not None and size <= len(old.encode())):
            continue
        if all(is_pointer_line(line) for line in text.splitlines() if line in added):
            continue
        refusals.append(
            f"{HUB}: section '{heading or '(above the first section)'}' is"
            f" {size} bytes, over the {HUB_SECTION_CAP_TARGET} budget of {cap}. Put the"
            " new text in the contributing/ topic file it belongs in and leave a"
            " pointer, or raise the budget with 'File-Size-Exception:"
            f" {HUB_SECTION_CAP_TARGET} - <reason>' (contributing/file-size-budget.md)."
        )
    return refusals


def default_load(root: Path) -> dict[str, int]:
    """``{part: bytes}`` of what every agent is pointed at before its task (#10104).

    A core section in the hub is already in the hub's bytes, so it counts once.
    """
    core = rules_for.must_read(root, list(rules_for.load_map(root)["core"]))
    return {
        CLAUDE_MD: len(read_bytes_if_present(root / CLAUDE_MD) or b""),
        "the hub": len(read_bytes_if_present(root / HUB) or b""),
        "core sections": sum(s.size for s in core if s.file != HUB),
    }


def core_bytes(root: Path) -> int:
    """Bytes of the review map's ``core`` sections, those in the hub among them."""
    names = list(rules_for.load_map(root)["core"])
    return sum(section.size for section in rules_for.must_read(root, names))


def core_refusal(cap: int | None, size: int) -> str | None:
    """Why the ``core`` delivery class is refused, or ``None``: over its budget."""
    if cap is None or size <= cap:
        return None
    return (
        f"the core rules are {size} bytes, over the {CORE_CAP_TARGET} budget of {cap}."
        " Every change reads them, so a rule that moves into core costs another"
        " rule's space: move one to a route, or raise the budget with"
        f" 'File-Size-Exception: {CORE_CAP_TARGET} - <reason>'"
        " (contributing/rule-delivery.md)."
    )


def memory_index_bytes() -> int | None:
    """The largest ``MEMORY.md`` on this host, or ``None``. Printed, never judged:
    it is outside the tree, so a verdict that read it would differ from CI's."""
    sizes: list[int] = []
    for path in Path.home().glob(MEMORY_INDEXES):
        with contextlib.suppress(OSError):
            sizes.append(path.stat().st_size)
    return max(sizes, default=None)


def default_load_refusal(cap: int | None, parts: dict[str, int]) -> str | None:
    """Why the default load is refused, or ``None``: over its ceiling (#10104)."""
    total = sum(parts.values())
    if cap is None or total <= cap:
        return None
    return (
        f"the default load is {total} bytes, over the {DEFAULT_LOAD_CAP_TARGET} ceiling"
        f" of {cap}. Every agent is pointed at it before its task, so move text out"
        " of CLAUDE.md, the hub or a core section, or raise the ceiling with"
        f" 'File-Size-Exception: {DEFAULT_LOAD_CAP_TARGET} - <reason>'"
        " (contributing/file-size-budget.md)."
    )


def default_load_phrase(cap: int, parts: dict[str, int]) -> str:
    """The one line each run prints for the default load."""
    total = sum(parts.values())
    shown = ", ".join(f"{name} {size}" for name, size in parts.items())
    memory = memory_index_bytes()
    extra = (
        "" if memory is None else f"; MEMORY.md on this host adds {memory}, not gated"
    )
    return (
        f"file-size: default load {total} bytes (about {total // 4} tokens): {shown};"
        f" ceiling {cap}{extra}."
    )
