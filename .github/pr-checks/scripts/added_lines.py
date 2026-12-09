"""The line numbers a change ADDS since a merge base, per file (#10443).

A diff-scoped gate judges only what a change adds, so a line ``main`` gained
after the branch forked is in nobody's delta and a newer pull request cannot
turn an older one red (#10271). This module is the one reader of that delta.
It also names the paths the change removed (:func:`removed_paths`), for a gate
that refuses a removal rather than an addition (#10428).

Why it does not parse ``+++`` headers
--------------------------------------
Reading file names out of a patch is where an earlier reader went wrong
(review of #10446): an added content line that begins ``++ `` prints as
``+++ ...`` and reads as a header; git C-quotes a non-ASCII path and appends a
TAB to a path holding a space; ``diff.noprefix`` drops the ``b/`` a parser
strips. So the file list comes from ``--name-status -z`` (raw bytes, NUL
separated, no prefix and no quoting), and each file's own ``-U0`` patch is read
for its ``@@`` hunk headers only: a content line always starts with ``+``,
``-``, a space or a backslash, so a line starting ``@@`` is always a hunk
header. The added range comes from the header's new-side start and count, so no
content line is ever interpreted.

So the config that reshapes a patch's headers (``diff.noprefix``,
``diff.mnemonicPrefix``, ``core.quotePath``) cannot change what is read: no
header is parsed. What could change the hunks is overridden on the command
line: ``-M`` against ``diff.renames=false``, ``--inter-hunk-context=0`` against
``diff.interHunkContext`` (which fuses nearby hunks and so counts the unchanged
lines between them as added), ``--text`` against a ``-diff`` or ``binary``
attribute or a NUL byte (either makes git print ``Binary files differ`` with no
hunk, which would read as zero added lines), ``--no-color``, ``--no-ext-diff``
and ``--no-textconv``. Pathspecs are literal, so a path holding ``*`` or ``[``
names only itself. ``tests/test_no_committed_baseline_10443.py`` plants each.

What counts as added
--------------------
* Renames are detected (``-M``), so a file moved unchanged adds no line, and a
  moved file that was also edited adds only its edited lines -- while git still
  pairs the two sides as a rename, which needs them to be at least 50% similar
  (git's default threshold). Similarity counts whitespace whatever
  ``ignore_whitespace`` says, so a move that also re-indents or reformats more
  than half the file is reported as a deletion plus an addition, and every line
  of it is added.
* Whitespace counts by default: indentation is meaning in Python and YAML, and
  the inside of a string literal is data, so a re-indented line or an edited
  literal is added. A caller passes ``ignore_whitespace=True`` (``-w``) only when
  whitespace cannot change what its predicate decides. No caller passes it
  today.
* A line moved from one file to a different, non-renamed file IS added: git
  records it as a deletion here and an addition there.
* Untracked files are not in the delta; a CI checkout holds none.
"""

from __future__ import annotations

import os
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

from working_tree_subject import git_binary

_HUNK = re.compile(
    rb"^@@ -(?P<old_start>\d+)(?:,(?P<old_count>\d+))?"
    rb" \+(?P<start>\d+)(?:,(?P<count>\d+))? @@"
)


class DeltaUnreadable(RuntimeError):
    """Git could not report the delta. A gate must not read this as no change."""


def _git(root: Path, *args: str) -> bytes:
    done = subprocess.run(  # noqa: S603  # fixed argv: the resolved git binary, the caller's root and this module's own subcommands
        [git_binary(), "--literal-pathspecs", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )
    if done.returncode != 0:
        stderr = done.stderr.decode("utf-8", errors="replace").strip()
        raise DeltaUnreadable(f"git {args[0]} failed: {stderr or done.returncode}")
    return done.stdout


def merge_base(root: Path, base: str) -> str:
    """The merge base of *base* and ``HEAD``. Refuses a *base* that opens with ``-``."""
    if base.startswith("-"):
        raise DeltaUnreadable(f"--base {base!r} is not a revision")
    return _git(root, "merge-base", base, "HEAD").decode().strip()


def _name_status(
    root: Path, since: str, renames: str = "-M"
) -> list[tuple[str, str, str]]:
    """``(status letter, old path, new path)`` for each file changed since *since*.

    *renames* is the ``-M`` option that decides which delete-and-add pairs git
    reports as one rename.
    """
    raw = _git(root, "diff", "--name-status", "-z", renames, "--no-ext-diff", since)
    fields = [os.fsdecode(f) for f in raw.split(b"\0")]
    rows: list[tuple[str, str, str]] = []
    index = 0
    while index < len(fields) and fields[index]:
        status = fields[index][0]
        if status in "RC":
            rows.append((status, fields[index + 1], fields[index + 2]))
            index += 3
            continue
        rows.append((status, fields[index + 1], fields[index + 1]))
        index += 2
    return rows


def changed_files(root: Path, since: str) -> list[tuple[str, str]]:
    """``(old path, new path)`` for each file the working tree changed since *since*.

    A deleted file is left out (it adds no line); an added or modified file has
    the same path on both sides.
    """
    return [
        (old, new) for status, old, new in _name_status(root, since) if status != "D"
    ]


def new_paths(root: Path, since: str) -> list[tuple[str | None, str]]:
    """``(old path, new path)`` for each path the tree holds that *since* did not.

    The old path is ``None`` for an added file and the moved-from path for a
    rename, so a gate on names can tell a move from a new file.
    """
    return [
        (None if status == "A" else old, new)
        for status, old, new in _name_status(root, since)
        if status in "AR"
    ]


def removed_paths(root: Path, since: str) -> list[tuple[str, str | None]]:
    """``(old path, new path)`` for each path *since* held that the tree no longer does.

    The new path is ``None`` for a deletion. Only an identical move pairs as a
    rename (``-M100%``): at git's default 50% a deleted file and an added
    near-copy of it under another name read as one rename, so a gate asking
    whether a file was lost would see a move and miss the loss.
    """
    return [
        (old, None if status == "D" else new)
        for status, old, new in _name_status(root, since, "-M100%")
        if status in "DR"
    ]


def _span(start: bytes, count: bytes | None) -> range:
    """The line numbers a hunk header's ``start,count`` names (no count is one line)."""
    first = int(start)
    return range(first, first + (1 if count is None else int(count)))


def hunk_lines(
    root: Path, since: str, old: str, new: str, *, ignore_whitespace: bool = False
) -> tuple[frozenset[int], frozenset[int]]:
    """``(removed line numbers in *old* at *since*, added line numbers in *new*)``.

    Read off the same ``-U0`` hunk headers as the added lines, so a removed line
    is one git reports gone (#17146: a shell block a split moved).
    """
    paths = [old] if old == new else [old, new]
    patch = _git(
        root,
        "diff",
        "-U0",
        "--inter-hunk-context=0",
        "-M",
        *(["-w"] if ignore_whitespace else []),
        "--text",
        "--no-color",
        "--no-ext-diff",
        "--no-textconv",
        since,
        "--",
        *paths,
    )
    removed: set[int] = set()
    added: set[int] = set()
    for line in patch.splitlines():
        hunk = _HUNK.match(line)
        if hunk:
            removed.update(_span(hunk.group("old_start"), hunk.group("old_count")))
            added.update(_span(hunk.group("start"), hunk.group("count")))
    return frozenset(removed), frozenset(added)


def added_lines(
    root: Path,
    since: str,
    keep: Callable[[str], bool],
    *,
    ignore_whitespace: bool = False,
) -> dict[str, frozenset[int]]:
    """``{new path: added line numbers}`` for each changed file *keep* accepts.

    A kept file that adds no line (a pure rename, a deletion of lines only, or
    a whitespace-only edit under *ignore_whitespace*) maps to an empty set, so a
    caller can say how many files it judged as well as how many lines.
    """
    return {
        new: hunk_lines(root, since, old, new, ignore_whitespace=ignore_whitespace)[1]
        for old, new in changed_files(root, since)
        if keep(new)
    }
