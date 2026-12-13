#!/usr/bin/env python3
"""Print the rulebook sections a reviewer reads for one diff, and the review tier.

The rulebook is ``CONTRIBUTING.md`` plus ``contributing/**.md``, less the
incident text of ``contributing/history/`` (#9990). Read whole it
is larger than a reviewing agent's context window, so a review that opens with
"read the rulebook" either stops at the ceiling or skims. This script reads the
changed paths and prints two lists, so the coverage of a review is the same on
every run:

* **must-read**: the sections the reviewer reads, each with its line range,
  and their byte total. It is ``core``, plus the hub sections and topic-file
  chunks of every route the diff matches. When more than ``ROUTE_CAP`` (3)
  routes match, or core plus all the matched routes is over the map's
  ``must_read_budget``, it is ``core`` plus the one nearest route (the deepest
  tier, then the most changed paths), and each other matched route is printed as
  one consult-only line with the size and headings of what it adds to the list
  (#11471, #11500). With the map's ``shortlist`` on (#12552), each route keeps
  only the names whose part names a changed path (the path, its file name, or
  a directory above it two levels deep or more) or that the diff text cites
  (``"Heading"``, ``#anchor``, or a whole file's path). Core and the edited
  rulebook sections are kept whole. A shortlisted list reads every matched
  route: only the budget caps it, not ``ROUTE_CAP``. The run prints the bytes
  the shortlist dropped, and those parts head the consult list.
* **consult**: every part of the rulebook the must-read list of this run does
  not hold, except the ``gate_enforced`` and ``reference`` sections, which are
  printed last. One line per hub section and per ``##`` chunk of a topic
  file, with its line range and byte size, grouped under the occasion to open
  it. It is not read by default.

A rule that sits only in the consult list is not read by the review. Some of
those rules are held by a CI gate and many are not. The budget keeps some
chunks that state a rule off every must-read list; such a chunk is printed
first on the consult list of each diff whose routes read another part of its
file, and the output says on every run that this happens. The split was made from
headings and sizes, not from a read of every rule, so the output says on every
run that the whole rulebook is still the backstop for a finding that fits no
listed part. The script does not claim a review reads the whole rulebook.

The routing is data: ``scripts/review_rules_map.json``.

* ``core`` is read for every diff.
* a ``routes`` row names path patterns, the sections those paths bring in, and
  the review tier they imply. Every row a changed path matches applies. A
  path's tier is the deepest among the rows that match it, and the diff's
  tier is the deepest among its paths (``tiers`` is ordered shallow to deep).
  A row marked ``"general": true`` sets a path's tier only when no other
  tiered row matches the path: it is the route for code no row describes, so
  its tier is the deepest, the run names each such path, and ``--check``
  refuses a tracked one. A row without a tier only adds sections; it does not
  route a path. A row with ``"ride_along": "<tier>"`` is never the nearest
  route while a path outside its own paths sets that tier or deeper (#11500).
  A row with ``"paths_from": "process-surface"`` also matches the process
  surface ``scripts/process_guards.py`` computes from its registry, so that
  surface is recorded once. ``touches`` says in words what the row's paths
  are; a consult line is written from it. A row marked ``"claims": true`` is
  the only row of a path it matches: the ``data`` row takes a checked-in data
  input, so a queue pin alone is not read as a script (#12552).
* ``must_read_budget`` is the most bytes ``core`` plus any ONE route may come
  to. ``--check`` fails above it, so growing a route is a reviewed change to
  this number. That is all the budget proves for one route. One file can
  match several routes: a diff reads the union of every route it matches
  (up to ``ROUTE_CAP``) only while the union fits the budget, and core plus the
  nearest route when it does not (#11471). ``--check`` prints the largest read
  of one tracked file, counted after that cap (#11500), and every run prints its
  measured size and says when it is over.
* ``consult`` rows say when to open a part: ``routes`` (the line is written
  from those routes' ``touches``, and it is printed first for a diff that
  matches one of them) or a ``when`` sentence. A row names a hub section, one
  chunk, or a whole topic file. A whole-file row gives the occasion for every
  chunk of the file that has no row of its own, and its ``chunks`` lists the
  chunks it stands for. Every ``##`` chunk of a topic file is named: in
  ``core``, in a route, in a row of its own or in a ``chunks`` list. A new
  ``##`` is therefore a change to the map. A part no ``consult`` row covers
  takes its occasion from the routes that read it. Whatever its row says, a
  part is also printed first for a diff that matches a route whose must-read
  list holds another part of the same topic file (every diff, when ``core``
  holds one).
* a ``##`` chunk whose first non-blank line is
  ``<!-- never-read: <reason> -->`` is data a script parses or renders (a
  table of rows, a ``BEGIN GENERATED`` region), not a rule (#9990, #15622):
  ``scripts/never_read_chunk.py``. No list holds it and no map row needs to name
  it. ``--check`` refuses a map row that does name it, because the marker
  and the row would disagree. The reason is required, and a comment lower
  in the chunk marks nothing.
* ``gate_enforced`` names sections a gate that runs in CI covers whole. They
  are left off the core list. A route may still name one, for the paths that
  implement the gate. A section a gate covers only in part is not listed here:
  the part the gate cannot see is routed as reading.
* ``reference`` names sections and files with no rule line (``RULE_LINE``):
  orientation and label tables. ``--check`` refuses one that has such a line.
* ``rulebook_paths`` names the files that ARE the rules. A diff that touches
  one also reads each rulebook section it edited (rev-pair mode; ``--paths``
  cannot know the edited lines and says so). A rev pair that changes the map
  also prints every name the change took off a must-read list, compared with
  the base's map, and "none" when there is none.

A pattern ending in ``/**`` matches everything under that directory. Any other
pattern is an ``fnmatch`` over the whole path, where ``*`` also crosses ``/``.

A section is named in one of three ways:

* its heading text. It is found in the hub first, then in the topic files, so
  a section that moves from the hub to a topic file keeps its row. The unit is
  a level-2 or level-3 heading and the text up to the next one.
* ``contributing/x.md``: the whole topic file.
* ``contributing/<x>.md#<Heading>``: one level-2 chunk of a topic file, from that
  ``##`` heading to the next ``##``. When no ``##`` has that heading it is a
  ``###`` unit of the file, so a rule under a large ``##`` can be read alone.
  A file routed by chunk has its text before the first ``##`` read with any
  of its chunks.

``problems()`` is the check ``--check`` runs (CI's ``audit-grep`` job and
``tests/test_review_rules_for_10593.py``): a name that resolves to nothing or
to two sections, a tracked file no route matches or only the general route
matches, a hub section in no list, a topic file nothing names, a ``##`` chunk
of a topic file nothing names, a ``chunks`` entry the file does not have, a
topic file that states a rule and has no part on any must-read list, a
``reference`` entry with a rule line, a ``consult`` row that does not say
when to open it, a route over the budget, a ``gate_enforced`` gate that is
not a file or that no workflow names. A changed path no route matches fails a
run (exit 2), and so does a rev pair that changed no path or whose head is an
ancestor of its base, because a silent fallback would be a review with no
rules.

Not seen: whether a route names the RIGHT sections for its paths, and whether
a chunk left to the consult list should be must-read. Both are judgements the
map's author makes and a reviewer of the map checks. The rule-line pattern is
five phrases, so a rule stated in other words is not counted as one. A
swapped ``<base> <head>`` is refused when the head is an ancestor of the
base, which is the case when the base has not moved since the branch was cut;
once both sides have commits the other lacks, the order cannot be told and
the diff is routed as given. A renamed path is routed by both its names. The
moved-off-must-read list compares names list by list: it does not see a rule
deleted from the rulebook, nor a section whose text was cut while its heading
stayed.

The ``model:`` and ``reviewer:`` lines after ``depth:`` come from
``scripts/review_model.py`` (#10026): the model is ``model_route.py``'s answer for
the diff, the effort is the reviewer agent type's.

Usage::

    scripts/review_rules_for.py <base> <head>      # the paths base...head changed
    scripts/review_rules_for.py --pr 11125         # the paths a pull request changes
    scripts/review_rules_for.py --paths a.py b.md  # these paths
    scripts/review_rules_for.py --pr 11125 --since 02e952ce5  # a delta review (#12676)
    scripts/review_rules_for.py --pr 11125 --print # also the text of each must-read part
    scripts/review_rules_for.py --pr 11125 --print --route process  # one route's text
    scripts/review_rules_for.py --pr 11125 --full  # also the consult list
    scripts/review_rules_for.py --pr 11125 --no-shortlist  # every part of each route
    scripts/review_rules_for.py --pr 11125 --budget 80000  # exit 3 over 80K tokens
    scripts/review_rules_for.py --check            # validate the map
    scripts/review_rules_for.py --measure          # the route's tokens for the sample

Sizes are in bytes and in tokens (``BYTES_PER_TOKEN`` = 4 bytes a token, the
estimate ``check_file_size.py`` uses). The first line is the must-read size in
tokens beside the budget: ``--budget`` in tokens, else the map's
``must_read_budget``. A list over a ``--budget`` given is refused (exit 3,
that first line only); with no ``--budget`` it is printed with a note. A section a gate covers whole is listed
as ``enforced by <gate>, skip``. ``--pr`` routes the paths ``gh`` lists, so like
``--paths`` it cannot see which rulebook sections a rulebook edit touched; a rev
pair can. ``--print`` appends the text of the must-read sections, in list order;
with ``--route <name>`` only the sections that route (or ``core``) brought in.

The default run is the route summary and the must-read list, each part with
its bytes and, in brackets, what brought it in: at most ``LINE_CAP`` (40) lines,
one line per file when the parts do not fit. ``--full`` adds the consult list,
the gated and reference sections and the never-read chunks. A reader that
closes the pipe (``--print | head``) ends the run with exit 0 and no traceback.

``--since <sha>`` routes only the paths changed since that sha, each side merged
onto ``origin/main`` as a re-review brief diffs it, so a delta review reads the
rules of the delta and not of the whole pull request. With ``--pr`` it falls
back to the whole pull request, with a note, when git cannot make the delta;
without ``--pr`` it exits 2. The labels still come from ``--pr``.

``--measure`` reads ``scripts/review_route_sample.json``: ten merged pull
requests and the paths each changed. It prints each one's must-read tokens next
to the whole hub's and the whole rulebook's, and exits 1 when the mean route
is a larger share of the rulebook than the file's ``max_share_of_rulebook``,
or when one entry's default output is over its ``max_default_output_bytes``.
That share is the efficiency metric ``review-route-tokens``
(``scripts/process_guards.json``). The sample's paths are frozen, so the figure
moves only when the map or the rulebook does.
"""

from __future__ import annotations

import argparse
import contextlib
import fnmatch
import functools
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NamedTuple

import model_route
import never_read_chunk
import review_model
from working_tree_subject import working_tree_files

ROOT = Path(__file__).resolve().parent.parent
MAP_RELATIVE = "scripts/review_rules_map.json"
SAMPLE_RELATIVE = "scripts/review_route_sample.json"
BYTES_PER_TOKEN = 4
#: More matched routes than this read core plus the nearest one only (#11471).
ROUTE_CAP = 3
#: The most lines the default run prints (#12552).
LINE_CAP = 40
#: File names too common to tie a rulebook part to one changed path.
_COMMON_NAMES = frozenset({"README.md", "__init__.py", "conftest.py", "package.json"})
HUB = "CONTRIBUTING.md"
TOPICS = "contributing"
#: Incident history moved out of the rules: no list holds it (#9990).
HISTORY = "contributing/history"
WORKFLOWS = ".github/workflows"
PROCESS_SURFACE = "process-surface"
WHOLE_FILE = "(whole file)"
PREAMBLE = "(before the first chunk)"
_NO_ROUTE = "no route with a tier matches it"
_ONLY_GENERAL = (
    "only the general route matches it, so no route names the rules of its surface"
)
_NOT_CHECKOUT = (
    "the head is not the commit this checkout is at: the line ranges below are "
    "the checkout's, and may not be the head's."
)
_ESTIMATE = "tokens are estimated at 4 bytes each (BYTES_PER_TOKEN), not counted"
_NO_PR_PATHS = (
    "gh listed no changed path (no such pull request, or gh is not signed in), "
    "so there is nothing to route."
)
_NO_PATHS = (
    "the rev pair changed no path, so there is nothing to route. Check the "
    "order: it is <base> <head>."
)
_NO_DELTA = (
    "no delta since {since} (git does not know the sha, a merge conflicts, or "
    "nothing changed): the rules below are those of the whole pull request."
)
_NO_DELTA_ALONE = (
    "no delta since {since} (git does not know the sha, a merge conflicts, or "
    "nothing changed), so there is nothing to route. Give --pr to route the "
    "whole pull request."
)
_CONSULT_MINE = "for the routes this diff matches:"
_CONSULT_OTHER = "for other routes and occasions:"
_NO_OCCASION = "the map names no occasion for it"
_HEURISTIC = (
    "note: this split is a heuristic made from headings and sizes, not from a "
    "read of every rule. Some chunks that state a rule are on the consult "
    "list only, because the must-read budget does not hold them. When a "
    "finding fits no listed part, the whole rulebook (CONTRIBUTING.md and "
    "contributing/**) is still the backstop."
)
_MIXED = (
    "The budget is proven for core plus ONE route. A diff that matches several "
    f"routes reads their union only while at most {ROUTE_CAP} routes match and "
    "the union fits the budget, else core plus the nearest route; each run "
    "prints its measured size."
)
_MAP_UNCOMPARED = (
    "this diff changes the map: --paths cannot compare it with its base. A rev "
    "pair lists every rule the change moved off a must-read list."
)
_SWAPPED = (
    "the head is an ancestor of the base, so the pair is swapped or the head "
    "is already merged. The order is <base> <head>."
)

#: What makes a line a rule for the ``reference`` check: a section holding one
#: is routed or put under ``consult``, never filed as orientation.
RULE_LINE = re.compile(r"(?i)\b(must|never|do not|may not|shall not)\b")

#: A routed unit is a level-2 or level-3 heading and the text up to the next
#: one. Deeper headings stay inside their parent, so a unit is never a fragment.
_HEADING = re.compile(r"^(#{1,6}) +(.+?)\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")

#: A section whose whole body is one link to a page: what a move leaves under
#: the old heading. The same shape ``tests/rulebook.py`` treats as a pointer.
_POINTER = re.compile(r"^[^\n\[]*\[[^\]\n]+\]\([^)\s]*\.md(?:#[^)\s]*)?\)\.?$")


@dataclass(frozen=True)
class Section:
    """One unit of the rulebook: where it is and how much a reader pays for it."""

    file: str
    heading: str
    first_line: int
    last_line: int
    size: int


#: The files read, and the units parsed, during one answer; None between
#: answers. A heading name is looked up in every topic file and one answer
#: looks up hundreds of names, so each file is read and parsed once per answer
#: instead of once per name (#11530). Dropped when the answer returns, so the
#: next answer reads a file edited in between.
_READING: dict[tuple[Any, ...], Any] | None = None


@contextlib.contextmanager
def _one_reading() -> Iterator[None]:
    """Hold each file's lines and units until the outermost answer returns."""
    global _READING  # noqa: PLW0603  # one answer's cache, dropped at its end
    if _READING is not None:
        yield
        return
    _READING = {}
    try:
        yield
    finally:
        _READING = None


def _reads_once[T](answer: Callable[..., T]) -> Callable[..., T]:
    """Run *answer* inside one reading: each rulebook file is read once."""

    @functools.wraps(answer)
    def wrapped(*args: Any, **kwargs: Any) -> T:
        with _one_reading():
            return answer(*args, **kwargs)

    return wrapped


def _remembered[T](key: tuple[Any, ...], compute: Callable[[], T]) -> T:
    """*compute*, kept for the rest of the answer when one is running."""
    if _READING is None:
        return compute()
    if key not in _READING:
        _READING[key] = compute()
    kept: T = _READING[key]
    return kept


def load_map(root: Path = ROOT) -> dict[str, Any]:
    loaded = json.loads((root / MAP_RELATIVE).read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise SystemExit(f"{MAP_RELATIVE}: the top level must be an object")
    return loaded


def rulebook_files(root: Path = ROOT) -> list[str]:
    """The hub, then every topic file, as repo-relative paths in path order."""
    return [HUB, *_remembered(("files", root), lambda: _list_topics(root))]


def _list_topics(root: Path) -> list[str]:
    """Walk the topic directory: the step ``rulebook_files`` keeps to once."""
    found = (
        path.relative_to(root).as_posix() for path in (root / TOPICS).rglob("*.md")
    )
    return sorted(path for path in found if not path.startswith(f"{HISTORY}/"))


def file_size(root: Path, relative: str) -> int:
    return len((root / relative).read_bytes())


def _read_lines(root: Path, relative: str) -> list[str]:
    """Read one file from disk: the step ``_lines`` keeps to once a reading."""
    return (root / relative).read_text(encoding="utf-8").splitlines()


def _lines(root: Path, relative: str) -> list[str]:
    return _remembered(("lines", root, relative), lambda: _read_lines(root, relative))


def _span(
    relative: str, heading: str, lines: list[str], first: int, last: int
) -> Section:
    size = sum(len(line.encode("utf-8")) + 1 for line in lines[first - 1 : last])
    return Section(relative, heading, first, last, size)


def _units(root: Path, relative: str, levels: tuple[int, ...]) -> list[Section]:
    key = ("units", root, relative, levels)
    return list(_remembered(key, lambda: _parse_units(root, relative, levels)))


def _parse_units(root: Path, relative: str, levels: tuple[int, ...]) -> list[Section]:
    """The units of one file that open at a heading of one of *levels*.

    A ``#`` line inside a code fence is a comment in a shell example, not a
    heading, so fenced lines are skipped.
    """
    lines = _lines(root, relative)
    starts: list[tuple[int, str]] = []
    fenced = False
    for number, line in enumerate(lines, start=1):
        if _FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        match = _HEADING.match(line)
        if match and len(match.group(1)) in levels:
            starts.append((number, match.group(2)))
    out = []
    for index, (first, heading) in enumerate(starts):
        last = starts[index + 1][0] - 1 if index + 1 < len(starts) else len(lines)
        out.append(_span(relative, heading, lines, first, last))
    return out


def sections_of(root: Path, relative: str) -> list[Section]:
    """The level-2 and level-3 units of one file, in file order."""
    return _units(root, relative, (2, 3))


def chunks_of(root: Path, relative: str) -> list[Section]:
    """The level-2 chunks of one file: each ``##`` heading to the next ``##``."""
    return _units(root, relative, (2,))


def never_read_chunks(root: Path, relative: str) -> list[Section]:
    """The ``##`` chunks of one file marked never-read (#9990).

    The marker is the chunk's first non-blank line after its heading, with a
    reason; a comment further down, or one with no reason, marks nothing.
    """
    lines = _lines(root, relative)
    out = []
    for chunk in chunks_of(root, relative):
        body = lines[chunk.first_line : chunk.last_line]
        first = next((line for line in body if line.strip()), "")
        if never_read_chunk.MARKER.match(first):
            out.append(chunk)
    return out


def _inside(section: Section, chunk: Section) -> bool:
    """Whether *section*, of the chunk's file, lies within *chunk*."""
    first, last = chunk.first_line, chunk.last_line
    return first <= section.first_line and section.last_line <= last


def preamble_of(root: Path, relative: str) -> Section | None:
    """The text of a file before its first ``##``, or None when there is none."""
    chunks = chunks_of(root, relative)
    last = chunks[0].first_line - 1 if chunks else 0
    if last < 1:
        return None
    return _span(relative, PREAMBLE, _lines(root, relative), 1, last)


def resolve(root: Path, name: str) -> list[Section]:
    """The sections *name* means: exactly one when the map is sound.

    The hub wins over the topic files, because a topic file's rationale often
    repeats the heading of the hub rule it explains. A hub section that is only
    a pointer to a page (what a move leaves, #10104) holds no rule, so the topic
    file's section of that name wins over it, as in ``tests/rulebook.py``.
    """
    if ".md#" in name:
        relative, heading = name.split("#", 1)
        if not (root / relative).is_file():
            return []
        found = [c for c in chunks_of(root, relative) if c.heading == heading]
        if found:
            return found
        return [s for s in sections_of(root, relative) if s.heading == heading]
    if name.endswith(".md"):
        if not (root / name).is_file():
            return []
        lines = _lines(root, name)
        return [Section(name, WHOLE_FILE, 1, len(lines), file_size(root, name))]
    in_hub = [s for s in sections_of(root, HUB) if s.heading == name]
    if in_hub and not all(is_pointer(root, s) for s in in_hub):
        return in_hub
    in_topics = [
        section
        for relative in rulebook_files(root)[1:]
        for section in sections_of(root, relative)
        if section.heading == name
    ]
    return in_topics or in_hub


def _yields_to_topic(root: Path, section: Section) -> bool:
    """Whether a hub pointer is read through the topic section it points at.

    A pointer a move left holds no rule: when the topic file has a section of
    that name, ``resolve`` returns that one (#10104), so the pointer needs no
    map row and no place on the consult list.
    """
    if section.file != HUB or not is_pointer(root, section):
        return False
    return all(found.file != HUB for found in resolve(root, section.heading))


def is_pointer(root: Path, section: Section) -> bool:
    """Whether the section is its heading and one line that links to a page."""
    body = _lines(root, section.file)[section.first_line : section.last_line]
    body = [line.strip() for line in body if line.strip()]
    return len(body) == 1 and bool(_POINTER.match(body[0]))


def matches(pattern: str, path: str) -> bool:
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2])
    return fnmatch.fnmatchcase(path, pattern)


@functools.cache
def process_surface(root: Path) -> tuple[str, ...]:
    """The process surface, from the one function the process-guard gate reads.

    Imported here because only a ``paths_from`` route needs it.
    """
    import process_guards

    registry = process_guards.load_registry(root / process_guards.REGISTRY_PATH)
    return tuple(process_guards.surface_globs(registry, root))


def route_patterns(route: dict[str, Any], root: Path) -> list[str]:
    patterns: list[str] = list(route.get("paths", []))
    if route.get("paths_from") == PROCESS_SURFACE:
        patterns += process_surface(root)
    return patterns


def routes_for(
    rules: dict[str, Any], path: str, root: Path = ROOT
) -> list[dict[str, Any]]:
    """The rows *path* matches. A ``claims`` row that matches is the only one."""
    hit = [
        route
        for route in rules["routes"]
        if any(matches(pattern, path) for pattern in route_patterns(route, root))
    ]
    return [route for route in hit if route.get("claims")] or hit


def sets_a_tier(routes: list[dict[str, Any]]) -> bool:
    """A path is routed only when a route that sets a tier matches it.

    A route without a tier adds sections to paths another route already owns,
    so a path it alone matches would get rules and no review depth.
    """
    return any("tier" in route for route in routes)


def tier_routes(routes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The routes that set one path's tier.

    A ``general`` route describes no surface, so it sets the tier only for a
    path no other tiered route matches.
    """
    tiered = [route for route in routes if "tier" in route]
    return [route for route in tiered if not route.get("general")] or tiered


def only_general(routes: list[dict[str, Any]]) -> bool:
    """Whether the general route is the one tiered route that matches a path."""
    tiered = tier_routes(routes)
    return bool(tiered) and all(route.get("general") for route in tiered)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    command = ["git", "-C", str(root), *args]
    return subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603, S607  # "git" resolved on PATH


def changed_paths(root: Path, base: str, head: str) -> list[str]:
    """The paths ``base...head`` changed, a deleted path included.

    A rename is two paths, the one it left and the one it took: a source file
    moved to a docs path is still a change to the source tree. The diff is
    taken by the one function that already takes it for a pull request's path
    list, imported here because it is needed for one mode only and its module
    is large.
    """
    from dispatch_collisions import changed_paths as paths_of_range

    return list(paths_of_range(root, head, base, renames=False))


class Delta(NamedTuple):
    """The paths a re-review is briefed to look at, and their diff."""

    paths: list[str]
    diff: str | None


def _merged_tree(root: Path, rev: str) -> str | None:
    """The tree of *rev* merged onto ``origin/main``, or None if git cannot make it."""
    done = _git(
        root, "merge-tree", "--write-tree", "--end-of-options", "origin/main", rev
    )
    lines = done.stdout.splitlines()
    return lines[0] if done.returncode == 0 and lines else None


def delta_paths(root: Path, since: str) -> Delta | None:
    """The paths changed since *since*, each side merged onto main (#12676).

    It is the delta a re-review brief diffs (``brief_derived.review_scope``), so
    the rules read are those of the paths the reviewer looks at, and main's own
    moves drop out. A rename is both its names. None when git does not know the
    sha (a force-push), a merge conflicts, or the delta changed no path: the
    caller then routes the whole pull request.
    """
    before, after = _merged_tree(root, since), _merged_tree(root, "HEAD")
    if before is None or after is None:
        return None
    names = _git(
        root, "diff", "--name-only", "--no-renames", "--end-of-options", before, after
    )
    paths = names.stdout.splitlines()
    if not paths:
        return None
    shown = _git(root, "diff", "--end-of-options", before, after)
    return Delta(paths, shown.stdout if shown.returncode == 0 else None)


def is_checkout(root: Path, head: str) -> bool:
    """Whether *head* is the commit this checkout is at.

    The line ranges are read from the checkout, so they are the head's only
    when the two are one commit.
    """
    asked = _git(
        root,
        "rev-parse",
        "--verify",
        "--quiet",
        "--end-of-options",
        f"{head}^{{commit}}",
    )
    here = _git(root, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    return asked.returncode == 0 and asked.stdout.strip() == here.stdout.strip()


def head_is_ancestor_of_base(root: Path, base: str, head: str) -> bool:
    """Whether every commit of *head* is already in *base*: a swapped pair.

    ``merge-base --is-ancestor`` exits 0 for yes and 1 for no. Any other status
    is a rev git does not know, which the diff then reports in its own words.
    """
    done = _git(root, "merge-base", "--is-ancestor", "--end-of-options", head, base)
    return done.returncode == 0


def is_rulebook(rules: dict[str, Any], path: str) -> bool:
    return any(matches(pattern, path) for pattern in rules.get("rulebook_paths", []))


def edited_sections(
    root: Path, base: str, head: str, paths: list[str]
) -> list[Section]:
    """The rulebook sections of this checkout that ``base...head`` edited.

    A hunk that only deletes lines names the section the deletion sits in. The
    line numbers are the head's, so the checkout must be at the head. The text
    of a file before its first unit is a unit here too, and a rulebook path
    with no routed unit (``CLAUDE.md``, the review prompt) is listed whole.
    """
    out: list[Section] = []
    present = set(rulebook_files(root))
    for path in paths:
        if not path.endswith(".md") or not (root / path).is_file():
            continue
        if path not in present:
            out += resolve(root, path)
            continue
        sections = sections_of(root, path)
        if sections and sections[0].first_line > 1:
            lead = sections[0].first_line - 1
            sections.insert(0, _span(path, PREAMBLE, _lines(root, path), 1, lead))
        diff = _git(
            root, "diff", "-U0", "--end-of-options", f"{base}...{head}", "--", path
        )
        if diff.returncode != 0:
            raise SystemExit(f"git diff of {path} failed: {diff.stderr.strip()}")
        for line in diff.stdout.splitlines():
            hunk = _HUNK.match(line)
            if not hunk:
                continue
            first = int(hunk.group(1))
            last = first + max(int(hunk.group(2) or "1"), 1) - 1
            for section in sections:
                edited = section.first_line <= last and first <= section.last_line
                if edited and section not in out:
                    out.append(section)
    return out


def _named(rules: dict[str, Any]) -> list[tuple[str, str]]:
    """Every section name the map uses, with the list that uses it."""
    out = [("core", name) for name in rules["core"]]
    for route in rules["routes"]:
        out += [(f"route {route['name']}", name) for name in route["read"]]
    out += [("consult", row["section"]) for row in rules["consult"]]
    out += [("gate_enforced", row["section"]) for row in rules["gate_enforced"]]
    out += [("reference", row["section"]) for row in rules["reference"]]
    return out


def _gate_rule_problems(root: Path, row: dict[str, Any]) -> list[str]:
    """A section may be skipped only when the gate enforces EVERY rule line in it.

    ``rules`` maps a quote of each rule line to a check the gate file holds.
    """
    found = resolve(root, row["section"])
    if len(found) != 1:
        return []
    section = found[0]
    body = _lines(root, section.file)[section.first_line - 1 : section.last_line]
    mapped = row.get("rules", [])
    gate_text = (root / row["gate"]).read_text(encoding="utf-8")
    out = [
        f"gate_enforced: {row['section']!r} rule line {line[:60]!r} has no entry "
        "in `rules` naming the gate's check; map it, or drop the skip"
        for line in body
        if RULE_LINE.search(line) and not any(m["quote"] in line for m in mapped)
    ]
    for entry in mapped:
        if not any(entry["quote"] in line for line in body):
            out.append(
                f"gate_enforced: quote {entry['quote']!r} is not in {row['section']!r}"
            )
        if entry["check"] not in gate_text:
            out.append(
                f"gate_enforced: check {entry['check']!r} is not in {row['gate']!r}"
            )
    return out


def runs_in_ci(root: Path, gate: str) -> bool:
    """Whether a workflow is, or names, *gate*: a hook CI never runs is no gate."""
    if gate.startswith(WORKFLOWS + "/"):
        return True
    workflows = sorted((root / WORKFLOWS).glob("*.y*ml"))
    return any(gate in path.read_text(encoding="utf-8") for path in workflows)


def _never_read_problems(root: Path) -> list[str]:
    """A marked chunk holds a rule line only as data (#9990, #15622).

    A marker takes a chunk off every list, so a sentence in it that states a
    rule would be read by no one. ``scripts/never_read_chunk.py`` says which
    lines are data: the marker, a table row, a ``BEGIN GENERATED`` region.
    """
    out = []
    for relative in rulebook_files(root):
        lines = _lines(root, relative)
        for chunk in never_read_chunks(root, relative):
            first, last = chunk.first_line, chunk.last_line
            for number in never_read_chunk.rule_lines(lines, first, last, RULE_LINE):
                out.append(
                    f"{relative}:{number}: a rule line inside the chunk "
                    f"{chunk.heading!r}, which is marked never-read: move it "
                    "to a chunk a list holds"
                )
    return out


@_reads_once
def problems(root: Path = ROOT, files: list[str] | None = None) -> list[str]:
    """Everything wrong with the map against this tree; empty when it is sound.

    *files* is the tree's tracked files; a test passes its own to plant one.
    """
    rules = load_map(root)
    out: list[str] = []
    tiers = rules["tiers"]
    for route in rules["routes"]:
        if "tier" in route and route["tier"] not in tiers:
            out.append(f"route {route['name']}: unknown tier {route['tier']!r}")
        if route.get("ride_along") and route["ride_along"] not in tiers:
            out.append(
                f"route {route['name']}: unknown ride_along tier "
                f"{route['ride_along']!r}"
            )
    reached: set[tuple[str, str]] = set()
    whole_files: set[str] = set()
    whole_read: set[str] = set()
    must_files: set[str] = set()
    for where, name in _named(rules):
        found = resolve(root, name)
        if not found:
            out.append(f"{where}: dangling section {name!r}")
        elif len(found) > 1:
            homes = ", ".join(f"{s.file}:{s.first_line}" for s in found)
            out.append(f"{where}: ambiguous section {name!r} ({homes})")
        for section in found:
            reached.add((section.file, section.heading))
            if any(
                _inside(section, chunk)
                for chunk in never_read_chunks(root, section.file)
            ):
                out.append(
                    f"{where}: {section.file}#{section.heading} is marked "
                    "never-read and is named here"
                )
            listed = where == "core" or where.startswith("route ")
            if listed:
                must_files.add(section.file)
            if section.heading == WHOLE_FILE:
                whole_files.add(section.file)
                if listed or where == "reference":
                    whole_read.add(section.file)
                    if never_read_chunks(root, section.file):
                        out.append(
                            f"{where}: {section.file} is named whole and holds "
                            "a chunk marked never-read, which would be read; "
                            f"name {section.file}#<heading> instead"
                        )
    for row in rules["gate_enforced"]:
        if not (root / row["gate"]).is_file():
            out.append(f"gate_enforced: gate {row['gate']!r} is not a file")
        elif not runs_in_ci(root, row["gate"]):
            out.append(f"gate_enforced: no workflow names gate {row['gate']!r}")
        else:
            out += _gate_rule_problems(root, row)
    out += _reference_problems(root, rules)
    out += _consult_problems(rules)
    out += _never_read_problems(root)
    budget = rules["must_read_budget"]
    for route in rules["routes"]:
        size = sum(s.size for s in must_read(root, rules["core"] + route["read"]))
        if size > budget:
            out.append(
                f"route {route['name']}: core plus this route is {size} bytes of "
                f"must-read, over must_read_budget ({budget}). Move a chunk to "
                "consult, or raise the budget as a reviewed change."
            )
    for path in working_tree_files(root=root) if files is None else files:
        hit = routes_for(rules, path, root)
        if not sets_a_tier(hit):
            out.append(f"unmapped path {path!r}: {_NO_ROUTE}")
        elif only_general(hit):
            out.append(f"unmapped path {path!r}: {_ONLY_GENERAL}")
    for section in sections_of(root, HUB):
        if (section.file, section.heading) in reached:
            continue
        if _yields_to_topic(root, section):
            continue
        out.append(f"unreachable hub section {section.heading!r}")
    stood_for = _stood_for(rules)
    for relative in rulebook_files(root)[1:]:
        out += _topic_problems(
            root,
            relative,
            reached | {(relative, h) for h in stood_for.get(relative, [])},
            named_whole=relative in whole_files,
            read_whole=relative in whole_read,
            on_a_must_read_list=relative in must_files,
        )
    for relative, headings in stood_for.items():
        if (root / relative).is_file():
            have = {chunk.heading for chunk in chunks_of(root, relative)}
            unread = {c.heading for c in never_read_chunks(root, relative)}
            out += [
                f"consult: {relative!r} lists chunk {heading!r}, which it does not have"
                for heading in headings
                if heading not in have
            ]
            out += [
                f"consult: {relative} lists chunk {heading!r}, which is marked never-read"
                for heading in headings
                if heading in unread
            ]
    return out


def _stood_for(rules: dict[str, Any]) -> dict[str, list[str]]:
    """Per topic file, the chunks its whole-file ``consult`` row stands for."""
    return {
        row["section"]: list(row["chunks"])
        for row in rules["consult"]
        if "chunks" in row
    }


def _topic_problems(
    root: Path,
    relative: str,
    named: set[tuple[str, str]],
    *,
    named_whole: bool,
    read_whole: bool,
    on_a_must_read_list: bool,
) -> list[str]:
    """What is wrong with how the map names one topic file.

    A whole-file ``consult`` row does not excuse a chunk: it would send a new
    ``##`` rule to the consult list with no change to the map. A file a
    must-read list or ``reference`` names whole needs no chunk named, because
    a new chunk is then read, or refused for its rule line.
    """
    if read_whole:
        return []
    unread = {c.first_line for c in never_read_chunks(root, relative)}
    chunks = [c for c in chunks_of(root, relative) if c.first_line not in unread]
    missed = [c.heading for c in chunks if (relative, c.heading) not in named]
    if not named_whole and (not chunks or len(missed) == len(chunks)):
        return [f"unreachable topic file {relative!r}"]
    out = [f"unreachable chunk {relative}#{heading}" for heading in missed]
    states_a_rule = any(RULE_LINE.search(line) for line in _lines(root, relative))
    if states_a_rule and not on_a_must_read_list:
        out.append(
            f"topic file {relative!r} states a rule and no part of it is on a "
            "must-read list; name a chunk in a route"
        )
    return out


def _reference_problems(root: Path, rules: dict[str, Any]) -> list[str]:
    """A ``reference`` entry that holds a rule line: it would be read by no one."""
    out = []
    for row in rules["reference"]:
        for section in resolve(root, row["section"]):
            body = _lines(root, section.file)
            for number in range(section.first_line, section.last_line + 1):
                if RULE_LINE.search(body[number - 1]):
                    out.append(
                        f"reference: {row['section']!r} states a rule at "
                        f"{section.file}:{number}; route it or list it under consult"
                    )
                    break
    return out


def _consult_problems(rules: dict[str, Any]) -> list[str]:
    """A ``consult`` row that cannot say when to open what it names."""
    touches = {route["name"]: route.get("touches", "") for route in rules["routes"]}
    out = []
    for row in rules["consult"]:
        named = row.get("routes", [])
        if not named and not row.get("when", "").strip():
            out.append(f"consult: {row['section']!r} does not say when to open it")
        for name in named:
            if name not in touches:
                out.append(f"consult: {row['section']!r} names unknown route {name!r}")
            elif not touches[name].strip():
                out.append(f"route {name}: no `touches`, which a consult line needs")
    return out


def when_to_open(rules: dict[str, Any], row: dict[str, Any]) -> str:
    """The clause after "open when" for one ``consult`` row."""
    if row.get("when"):
        return str(row["when"])
    touches = {route["name"]: route.get("touches", "") for route in rules["routes"]}
    said = [touches[name] for name in row.get("routes", []) if touches[name].strip()]
    if not said:
        return _NO_OCCASION
    return "the diff touches " + "; or ".join(said)


def must_read(
    root: Path, names: list[str], extra: list[Section] | None = None
) -> list[Section]:
    """The sections *names* resolve to, each topic file's preamble included.

    *extra* follows them: the rulebook sections a diff edited. A section already
    inside a listed span is not listed twice.
    """
    sections: list[Section] = []
    for name in names:
        for section in resolve(root, name):
            if section not in sections:
                sections.append(section)
    for relative in dict.fromkeys(s.file for s in sections if s.file != HUB):
        intro = preamble_of(root, relative)
        if intro is not None:
            sections.append(intro)
    sections += extra or []
    return _without_covered(sections)


@dataclass(frozen=True)
class Touched:
    """What a diff names: its changed paths, and its text when it was read."""

    paths: tuple[str, ...]
    diff: str | None


def needles(paths: tuple[str, ...]) -> set[str]:
    """The strings that tie a rulebook part to *paths*: each path, its file
    name unless a common one, and each directory above it two levels deep or
    more, with its slash (``scripts/queue_overrides/``, not ``scripts/``)."""
    out: set[str] = set()
    for path in paths:
        out.add(path)
        name = path.rsplit("/", 1)[-1]
        if name not in _COMMON_NAMES:
            out.add(name)
        parts = path.split("/")[:-1]
        out.update("/".join(parts[:depth]) + "/" for depth in range(2, len(parts) + 1))
    return out


def slug(heading: str) -> str:
    """GitHub's anchor of *heading*: lower case, punctuation dropped, spaces
    as hyphens."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def anchors(section: Section) -> tuple[str, ...]:
    """How a diff cites *section*: its heading in quotes or its ``#`` anchor,
    and a whole file by its path."""
    if section.heading == WHOLE_FILE:
        return (section.file,)
    return (f'"{section.heading}"', f"#{slug(section.heading)}")


def is_touched(root: Path, section: Section, touched: Touched) -> bool:
    """Whether *section* names a changed path, or the diff cites it (#12552)."""
    body = "\n".join(
        _lines(root, section.file)[section.first_line - 1 : section.last_line]
    )
    if any(needle in body for needle in needles(touched.paths)):
        return True
    return touched.diff is not None and any(a in touched.diff for a in anchors(section))


def shortlist(root: Path, names: list[str], touched: Touched) -> list[str]:
    """The *names* of one route a diff touches: a part of one of them names a
    changed path, or the diff cites it."""
    return [
        name
        for name in names
        if any(is_touched(root, section, touched) for section in resolve(root, name))
    ]


@dataclass(frozen=True)
class Consult:
    """One line of the consult list: what to open, and when."""

    section: Section
    when: str
    for_this_diff: bool


@dataclass(frozen=True)
class RouteLine:
    """A route the cap made consult-only: *adds* are the headings of its sections
    the list lacks, *size* their bytes (#11500)."""

    name: str
    size: int
    adds: list[str]


#: How many headings of a consult-only route's added sections are printed.
_ADDS_SHOWN = 3


def adds_text(adds: list[str]) -> str:
    if not adds:
        return "no section"
    count = f"{len(adds)} section{'s' if len(adds) > 1 else ''}"
    shown = adds[:_ADDS_SHOWN]
    if len(adds) > _ADDS_SHOWN:
        shown.append(f"and {len(adds) - _ADDS_SHOWN} more")
    return f"{count}: {'; '.join(shown)}"


def _ridden_over(rules: dict[str, Any], paths: list[str], root: Path) -> set[str]:
    """The ``ride_along`` routes that a path outside their own paths keeps out
    of the nearest slot: a path setting their named tier or a deeper one, so a
    rulebook edit beside a tooling change defers neither's rules (#11500)."""
    tiers: list[str] = rules["tiers"]
    out: set[str] = set()
    for ride in (route for route in rules["routes"] if route.get("ride_along")):
        floor = tiers.index(ride["ride_along"])
        for path in paths:
            matched = routes_for(rules, path, root)
            if any(route["name"] == ride["name"] for route in matched):
                continue
            if any(tiers.index(r["tier"]) >= floor for r in tier_routes(matched)):
                out.add(str(ride["name"]))
                break
    return out


def is_capped(routes: int, union: int, budget: int) -> bool:
    """Whether *routes* matched routes read only core plus the nearest: more
    than ``ROUTE_CAP``, or several whose *union* is over the *budget* (#11471)."""
    return routes > ROUTE_CAP or (routes > 1 and union > budget)


def nearest_route(rules: dict[str, Any], paths: list[str], root: Path) -> str:
    """The matched route of the deepest tier, then of the most changed paths.

    The deepest tier is the one that sets the diff's review depth, so the
    rules read and the depth agree. A route with no tier is shallowest. The
    general route counts only the paths whose tier it sets, the per-path rule
    of ``tier_routes``: a path no other tiered route matches. So it is nearest
    when such a path sets the diff's depth, and never when another route sets
    every path's tier (#11483 review B1). A remaining tie goes to the route
    the map lists first.
    """
    tiers: list[str] = rules["tiers"]
    hits: dict[str, int] = {}
    for path in paths:
        matched = routes_for(rules, path, root)
        described = any(not route.get("general") for route in tier_routes(matched))
        for route in matched:
            if route.get("general") and described:
                continue
            hits[route["name"]] = hits.get(route["name"], 0) + 1
    rows = [route for route in rules["routes"] if route["name"] in hits]
    ridden = _ridden_over(rules, paths, root)
    rows = [route for route in rows if route["name"] not in ridden]
    best = max(
        rows,
        key=lambda route: (
            tiers.index(route["tier"]) if "tier" in route else -1,
            hits[route["name"]],
            -rules["routes"].index(route),
        ),
    )
    return str(best["name"])


@dataclass(frozen=True)
class ReadingList:
    tier: str
    routes: list[str]
    sections: list[Section]
    consult: list[Consult]
    unmapped: list[str]
    gated: list[tuple[str, str]]
    rulebook: list[str]
    #: Paths only the general route matches: no route names their surface.
    general_only: list[str]
    #: The ``reference`` sections: on neither list, because they state no rule.
    reference: list[str]
    #: The matched routes the cap left off the must-read list (#11471).
    deferred: list[RouteLine] = field(default_factory=list)
    #: The parts of the read routes the shortlist left off the list (#12552).
    dropped: list[Section] = field(default_factory=list)
    #: Each must-read part's source: ``core``, the routes that read it, or
    #: ``edited``.
    why: dict[Section, str] = field(default_factory=dict)

    @property
    def size(self) -> int:
        return _size(self.sections)

    @property
    def consult_size(self) -> int:
        return sum(row.section.size for row in self.consult)


def rulebook_units(root: Path) -> list[Section]:
    """Every part of the rulebook a list can hold, in reading order.

    The hub's sections, then per topic file the text before its first ``##``
    and each ``##`` chunk. A topic file with no ``##`` is one unit.
    """
    out = list(sections_of(root, HUB))
    for relative in rulebook_files(root)[1:]:
        chunks = chunks_of(root, relative)
        if not chunks:
            out += resolve(root, relative)
            continue
        unread = {c.first_line for c in never_read_chunks(root, relative)}
        chunks = [c for c in chunks if c.first_line not in unread]
        intro = preamble_of(root, relative)
        out += [intro, *chunks] if intro is not None else chunks
    return out


def _uncovered(root: Path, unit: Section, sections: list[Section]) -> list[Section]:
    """The parts of *unit* the must-read list does not hold.

    A chunk with one ``###`` on the must-read list is listed by its other
    pieces, so no byte is counted on both lists.
    """
    if covered(unit, sections):
        return []
    split = unit.heading not in (WHOLE_FILE, PREAMBLE) and any(
        covered(section, [unit]) for section in sections
    )
    if not split:
        return [unit]
    return [
        piece
        for piece in sections_of(root, unit.file)
        if covered(piece, [unit]) and not covered(piece, sections)
    ]


def _occasion_rows(
    root: Path, rules: dict[str, Any]
) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[str, dict[str, Any]]]:
    """The row that says when to open a part: per part, and per file.

    A ``consult`` row wins. A part with none takes the routes that read it,
    and a file with no whole-file row the routes that read any part of it.
    """
    part: dict[tuple[str, str], dict[str, Any]] = {}
    whole: dict[str, dict[str, Any]] = {}
    for route in rules["routes"]:
        for name in route["read"]:
            for section in resolve(root, name):
                rows = [
                    part.setdefault((section.file, section.heading), {"routes": []})
                ]
                if section.file != HUB:
                    rows.append(whole.setdefault(section.file, {"routes": []}))
                for row in rows:
                    if route["name"] not in row["routes"]:
                        row["routes"].append(route["name"])
    for row in rules["consult"]:
        for section in resolve(root, row["section"]):
            if section.heading == WHOLE_FILE:
                whole[section.file] = row
            else:
                part[(section.file, section.heading)] = row
    return part, whole


def file_owners(root: Path, rules: dict[str, Any]) -> dict[str, set[str]]:
    """Per topic file, the routes whose must-read list holds a part of it.

    A file ``core`` reads a part of is owned by every route. The budget keeps
    some chunks that state a rule off every must-read list; the owner is how
    such a chunk still reaches the diffs that read its neighbours.
    """
    everyone = {route["name"] for route in rules["routes"]}
    lists = [(everyone, rules["core"])]
    lists += [({route["name"]}, route["read"]) for route in rules["routes"]]
    owners: dict[str, set[str]] = {}
    for who, names in lists:
        for name in names:
            for section in resolve(root, name):
                if section.file != HUB:
                    owners.setdefault(section.file, set()).update(who)
    return owners


def consult_list(
    root: Path, rules: dict[str, Any], sections: list[Section], matched: list[str]
) -> list[Consult]:
    """Every part of the rulebook *sections* does not hold, with its occasion.

    A part is for this diff when its ``consult`` row names a matched route, or
    when a matched route owns its file: the rest of a file a reviewer is
    reading is the first place to look. The ``gate_enforced`` and
    ``reference`` sections are left out: a run prints them under their own
    lines.
    """
    aside = {
        (section.file, section.heading)
        for kind in ("gate_enforced", "reference")
        for row in rules[kind]
        for section in resolve(root, row["section"])
    }
    part, whole = _occasion_rows(root, rules)
    owners = file_owners(root, rules)
    consult = []
    for unit in rulebook_units(root):
        if (unit.file, unit.heading) in aside or (unit.file, WHOLE_FILE) in aside:
            continue
        if _yields_to_topic(root, unit):
            continue
        row = part.get((unit.file, unit.heading))
        of_file = whole.get(unit.file, {})
        if row is None or ("section" not in row and "section" in of_file):
            row = of_file
        for section in _uncovered(root, unit, sections):
            wanted = set(row.get("routes", [])) | owners.get(unit.file, set())
            mine = bool(wanted & set(matched))
            consult.append(Consult(section, when_to_open(rules, row), mine))
    return consult


@_reads_once
def reading_list(
    paths: list[str],
    root: Path = ROOT,
    edited: list[Section] | None = None,
    with_consult: bool = True,
    touched: Touched | None = None,
) -> ReadingList:
    """What a reviewer of *paths* reads: core plus the matched routes' sections.

    Every matched route is read when at most ``ROUTE_CAP`` match and core plus
    all of them fit the map's ``must_read_budget``. When more match, or the
    union is over the budget, the list is core plus the one ``nearest_route``,
    and each other matched route is a ``RouteLine`` (#11471).

    *edited* is the rulebook sections the diff changed, read after the routed
    ones; a section already inside a listed span is not listed twice. Every
    other part of the rulebook follows as the consult list, the parts for this
    diff's routes first.

    *touched*, when the map's ``shortlist`` is on, keeps of each route only the
    names ``shortlist`` keeps; core is kept whole. A shortlisted list is capped
    by the budget alone, not by the route count, and what it left off the read
    routes is ``dropped`` (#12552).
    """
    rules = load_map(root)
    tiers: list[str] = rules["tiers"]
    names: list[str] = list(rules["core"])
    matched: list[str] = []
    unmapped: list[str] = []
    general_only: list[str] = []
    depth = 0
    for path in paths:
        hit = routes_for(rules, path, root)
        if not sets_a_tier(hit):
            unmapped.append(path)
        elif only_general(hit):
            general_only.append(path)
        for route in hit:
            if route["name"] not in matched:
                matched.append(route["name"])
        for route in tier_routes(hit):
            depth = max(depth, tiers.index(route["tier"]))
    by_name = {route["name"]: route for route in rules["routes"]}
    short_by = touched if rules.get("shortlist") else None
    reads = {name: list(by_name[name]["read"]) for name in matched}
    if short_by is not None:
        reads = {name: shortlist(root, read, short_by) for name, read in reads.items()}
    union = must_read(root, names + [n for name in matched for n in reads[name]])
    count = len(matched) if short_by is None else min(len(matched), ROUTE_CAP)
    capped = is_capped(count, _size(union), rules["must_read_budget"])
    reading = [nearest_route(rules, paths, root)] if capped else matched
    sections = must_read(
        root, names + [n for name in reading for n in reads[name]], edited
    )
    whole = must_read(
        root, names + [n for name in reading for n in by_name[name]["read"]]
    )
    core = must_read(root, names)
    routed = {name: must_read(root, reads[name]) for name in reading}
    why = {
        s: "core"
        if covered(s, core)
        else ", ".join(n for n in reading if covered(s, routed[n])) or "edited"
        for s in sections
    }
    deferred: list[RouteLine] = []
    for name in matched if capped else []:
        if name not in reading:
            rest = must_read(root, reads[name])
            added = [s for s in rest if not covered(s, sections)]
            deferred.append(RouteLine(name, _size(added), [s.heading for s in added]))
    read = {s.heading for s in sections}
    gated = [
        (row["section"], row["gate"])
        for row in rules["gate_enforced"]
        if row["section"] not in read
    ]
    reference = [
        row["section"] for row in rules["reference"] if row["section"] not in read
    ]
    rulebook = [path for path in paths if is_rulebook(rules, path)]
    return ReadingList(
        tiers[depth],
        matched,
        sections,
        consult_list(root, rules, sections, matched) if with_consult else [],
        unmapped,
        gated,
        rulebook,
        general_only,
        reference,
        deferred,
        [s for s in whole if not covered(s, sections)],
        why,
    )


def _size(sections: list[Section]) -> int:
    return sum(section.size for section in sections)


def covered(section: Section, sections: list[Section]) -> bool:
    """Whether a listed span of the same file holds all of *section*."""
    return any(
        other.file == section.file
        and other.first_line <= section.first_line
        and section.last_line <= other.last_line
        for other in sections
    )


def _without_covered(sections: list[Section]) -> list[Section]:
    """Drop a span that lies inside another listed span of the same file."""
    kept: list[Section] = []
    for section in sections:
        inside = any(
            other is not section
            and other.file == section.file
            and other.first_line <= section.first_line
            and section.last_line <= other.last_line
            and (other.first_line, other.last_line)
            != (section.first_line, section.last_line)
            for other in sections
        )
        if not inside and section not in kept:
            kept.append(section)
    return kept


def rulebook_size(root: Path = ROOT) -> int:
    return sum(file_size(root, relative) for relative in rulebook_files(root))


def _must_read_lists(rules: dict[str, Any]) -> dict[str, list[str]]:
    """The must-read lists of one map, by name: ``core`` and each route's."""
    lists = {"core": list(rules.get("core", []))}
    for route in rules.get("routes", []):
        lists[f"route {route['name']}"] = list(route.get("read", []))
    return lists


def _landing(root: Path, new: dict[str, Any], name: str, where: str) -> str:
    """Where a name a must-read list dropped is now."""
    for kind in ("reference", "gate_enforced"):
        if name in [row["section"] for row in new.get(kind, [])]:
            return f"{kind}: on neither list"
    if not resolve(root, name):
        return "off both lists: the name resolves to nothing in this checkout"
    still = [
        other
        for other, names in _must_read_lists(new).items()
        if name in names and other != where
    ]
    if still:
        return "consult for these paths; still must-read for " + ", ".join(still)
    return "consult"


def demotions(root: Path, old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Every name a change to the map took off a must-read list.

    Compared list by list, because a rule dropped from one route is no longer
    read for that route's paths even when another route keeps it. A name that
    moved into ``core`` is read for every diff and is not reported. A route's
    path pattern that is gone is reported too: the paths it matched lost the
    whole route.
    """
    out = []
    lists = _must_read_lists(new)
    for where, names in _must_read_lists(old).items():
        for name in names:
            if name in lists.get(where, []) or name in lists["core"]:
                continue
            out.append(f"{where}: {name!r} -> {_landing(root, new, name, where)}")
    patterns = {r["name"]: r.get("paths", []) for r in new.get("routes", [])}
    for route in old.get("routes", []):
        for pattern in route.get("paths", []):
            if pattern not in patterns.get(route["name"], []):
                out.append(f"route {route['name']}: no longer matches {pattern!r}")
    return out


def map_change(root: Path, base: str, head: str) -> list[str]:
    """The lines a run prints about a rev pair's change to the map."""
    title = "moved off a must-read list by this diff's change to the map:"
    fork = (
        _git(root, "merge-base", "--end-of-options", base, head).stdout.strip() or base
    )
    shown = _git(root, "show", "--end-of-options", f"{fork}:{MAP_RELATIVE}")
    if shown.returncode != 0:
        return [title, "  not compared: the base has no map"]
    moved = demotions(root, json.loads(shown.stdout), load_map(root))
    return [title, *[f"  {line}" for line in moved or ["none"]]]


def _consult_lines(result: ReadingList) -> list[str]:
    """The consult list: per occasion and file, one line per part."""
    lines: list[str] = []
    for label, wanted in ((_CONSULT_MINE, True), (_CONSULT_OTHER, False)):
        groups: dict[tuple[str, str], list[Section]] = {}
        for row in result.consult:
            if row.for_this_diff is wanted:
                groups.setdefault((row.section.file, row.when), []).append(row.section)
        if groups:
            lines.append(f"  {label}")
        for (name, when), members in groups.items():
            size = sum(section.size for section in members)
            lines.append(f"    {name}  {size}  open when {when}")
            for section in members:
                where = f"{section.first_line}-{section.last_line}"
                lines.append(f"      {where}  {section.size}  {section.heading}")
    return lines


def render(
    result: ReadingList,
    root: Path = ROOT,
    edited_known: bool = True,
    notes: list[str] | None = None,
    budget_tokens: int | None = None,
    model: list[str] | None = None,
    lead: list[str] | None = None,
) -> str:
    """The printed run. *notes* are the lines only a rev pair can produce.

    *lead* is printed before the must-read list, so a reader sees it first.

    *model* is the model and effort lines of ``review_model`` (#10026).

    This is the whole run, ``--full``; ``summary`` is the default (#12552).
    """
    lines = _head_lines(result, root, budget_tokens, model, lead)
    for section in result.sections:
        where = f"{section.file}:{section.first_line}-{section.last_line}"
        lines.append(f"  {where}  {section.size}  {section.heading}")
    lines += _rulebook_lines(result, edited_known)
    lines += notes or []
    lines.append(
        f"consult: {len(result.consult)} parts, {result.consult_size} bytes: "
        "every part of the rulebook not listed above. Not read by this "
        "review; some are held by a CI gate. Open a part when its line says."
    )
    lines += _consult_lines(result)
    lines.append("not listed, because a gate that runs in CI covers it whole:")
    lines += [
        f"  {heading}  enforced by {gate}, skip" for heading, gate in result.gated
    ]
    lines.append("not listed, because it states no rule line:")
    lines += [f"  {heading}" for heading in result.reference]
    lines += _never_read_lines(root)
    lines.append(_HEURISTIC)
    return "\n".join(lines)


def summary(
    result: ReadingList,
    root: Path = ROOT,
    edited_known: bool = True,
    notes: list[str] | None = None,
    budget_tokens: int | None = None,
    model: list[str] | None = None,
    lead: list[str] | None = None,
) -> str:
    """The default run: the route summary and the must-read list, in at most
    ``LINE_CAP`` lines (#12552). Each part is printed with where it is, its
    bytes and, in brackets, what brought it in. When the parts do not fit,
    each file is one line with the line ranges of its parts; when the files
    do not fit, the last line says how many ``--full`` adds.
    """
    head = _head_lines(result, root, budget_tokens, model, lead)
    tail = [
        *_rulebook_lines(result, edited_known),
        *(notes or []),
        f"consult: {len(result.consult)} parts, {result.consult_size} bytes, not "
        "read by this review: --full lists each with when to open it.",
        _HEURISTIC,
    ]
    room = max(LINE_CAP - len(head) - len(tail), 1)
    parts = [
        f"  {s.file}:{s.first_line}-{s.last_line}  {s.size}  "
        f"[{result.why.get(s, 'core')}] {s.heading}"
        for s in result.sections
    ]
    if len(parts) > room:
        parts = _file_lines(result)
    if len(parts) > room:
        parts = parts[: room - 1] + [
            f"  and {len(parts) - room + 1} more files: --full lists every part"
        ]
    return "\n".join(head + parts + tail)


def _file_lines(result: ReadingList) -> list[str]:
    """The must-read list one line per file: bytes, sources, line ranges."""
    files: dict[str, list[Section]] = {}
    for section in result.sections:
        files.setdefault(section.file, []).append(section)
    lines = []
    for name, members in files.items():
        why = ", ".join(dict.fromkeys(result.why.get(s, "core") for s in members))
        ranges = ", ".join(f"{s.first_line}-{s.last_line}" for s in members)
        lines.append(f"  {name}  {_size(members)}  [{why}] lines {ranges}")
    return lines


def _rulebook_lines(result: ReadingList, edited_known: bool) -> list[str]:
    """What a ``--paths`` run cannot see of a rulebook edit, said in the run."""
    lines = []
    if result.rulebook and not edited_known:
        lines.append(
            "also read, whole, every rulebook section this diff edits "
            "(--paths cannot see which; a rev pair lists them): "
            + ", ".join(result.rulebook)
        )
    if MAP_RELATIVE in result.rulebook and not edited_known:
        lines.append(_MAP_UNCOMPARED)
    return lines


def _head_lines(
    result: ReadingList,
    root: Path,
    budget_tokens: int | None,
    model: list[str] | None,
    lead: list[str] | None,
) -> list[str]:
    """The route summary both runs print first, up to the must-read count."""
    rules = load_map(root)
    total = rulebook_size(root)
    budget = rules["must_read_budget"]
    lines = [
        size_line(result, rules, budget_tokens),
        f"tier: {result.tier}",
        f"depth: {rules['tier_depth']}",
        *(model or []),
        *(lead or []),
        f"routes: {', '.join(result.routes) or '(none)'}",
    ]
    lines += [
        f"no route names the rules of {path}'s surface: only the general route "
        "matches it, so it is reviewed at that route's tier. Add a route to "
        f"{MAP_RELATIVE}."
        for path in result.general_only
    ]
    if result.deferred:
        read = [r for r in result.routes if r not in {d.name for d in result.deferred}]
        lines.append(
            f"must-read routes: core plus {', '.join(read)}, the nearest route "
            f"(the deepest tier, then the most changed paths): "
            f"{_why_capped(result, budget)}, so each other route is consult-only:"
        )
        lines += [
            f"  consult-only route {row.name}  about {tokens_of(row.size)} tokens  "
            f"adds {adds_text(row.adds)}"
            for row in result.deferred
        ]
    lines.append(
        f"must-read: {len(result.sections)} sections, {result.size} bytes "
        f"(about {tokens_of(result.size)} tokens at 4 bytes each; the whole rulebook is {total} "
        f"bytes, about {tokens_of(total)} tokens)"
    )
    if result.size > budget:
        lines.append(
            f"  over the budget of {budget} bytes by {result.size - budget}. "
            "The budget is proven for core plus one route and this diff "
            f"matches {len(result.routes)}. This list may not fit beside the "
            "diff: read it in passes."
        )
    if result.dropped:
        dropped = _size(result.dropped)
        lines.append(
            f"shortlist: {len(result.dropped)} parts of the read routes, {dropped} "
            f"bytes (about {tokens_of(dropped)} tokens), dropped: they name no "
            "changed path and the diff cites none of them. They head the consult "
            "list (--full); --no-shortlist reads them."
        )
    return lines


def _never_read_lines(root: Path) -> list[str]:
    """What the lists leave out by a never-read marker, said in the run (#9990)."""
    out = []
    for relative in rulebook_files(root):
        lines = _lines(root, relative)
        for chunk in never_read_chunks(root, relative):
            marker = next(line for line in lines[chunk.first_line :] if line.strip())
            reason = marker.strip().removeprefix("<!--").removesuffix("-->").strip()
            inner = [
                s.heading
                for s in sections_of(root, relative)
                if s.first_line != chunk.first_line and _inside(s, chunk)
            ]
            out.append(
                f"  {relative}#{chunk.heading}  {chunk.size} bytes  {reason}"
                + (f"; holds {'; '.join(inner)}" if inner else "")
            )
    if out:
        out.insert(
            0, "not listed, because it is marked never-read (data a script parses):"
        )
    return out


@_reads_once
def check_report(root: Path, files: list[str] | None = None) -> str:
    """What ``--check`` prints for a sound map: what it proved, and what not."""
    rules = load_map(root)
    budget = rules["must_read_budget"]
    witness: dict[tuple[str, ...], str] = {}
    for path in working_tree_files(root=root) if files is None else files:
        names = tuple(route["name"] for route in routes_for(rules, path, root))
        witness.setdefault(names, path)
    lists = {
        names: reading_list([path], root, with_consult=False)
        for names, path in witness.items()
    }
    read = {names: result.size for names, result in lists.items()}
    capped = sum(bool(result.deferred) for result in lists.values())
    largest = max(read, key=lambda names: read[names])
    return "\n".join(
        [
            "review rules map: sound",
            f"{_MIXED} The budget is {budget} bytes.",
            f"measured: one tracked file matches one of {len(read)} sets of "
            f"routes, and {capped} of them are capped (more than {ROUTE_CAP} "
            "routes, or a union over the budget), so core plus the nearest route "
            f"is read for those. The largest read of one file is {read[largest]} "
            f"bytes ({', '.join(largest)}), counted after the cap.",
        ]
    )


def _why_capped(result: ReadingList, budget: int) -> str:
    """Why the must-read list is core plus one route: the count or the size."""
    if len(result.routes) > ROUTE_CAP:
        return f"{len(result.routes)} routes match, more than {ROUTE_CAP}"
    return (
        f"{len(result.routes)} routes match and their union is over the budget "
        f"of {budget} bytes"
    )


def budget_of(rules: dict[str, Any], budget_tokens: int | None) -> int:
    """The must-read budget in tokens: *budget_tokens*, else the map's."""
    if budget_tokens is None:
        return tokens_of(rules["must_read_budget"])
    return budget_tokens


def size_line(
    result: ReadingList, rules: dict[str, Any], budget_tokens: int | None
) -> str:
    """The first printed line: the must-read size in tokens, and the budget."""
    return (
        f"must-read size: about {tokens_of(result.size)} tokens "
        f"(budget {budget_of(rules, budget_tokens)} tokens)"
    )


def tokens_of(size: int) -> int:
    """About how many tokens *size* bytes cost: the 4-bytes-a-token estimate."""
    return size // BYTES_PER_TOKEN


@_reads_once
def core_tokens(root: Path = ROOT) -> int:
    """About how many tokens ``core`` alone costs: what every review reads.

    Core with the preamble of each topic file it reads from, and no route. The
    ``review-core-tokens`` baseline of ``scripts/efficiency_baselines.txt`` holds
    it down (#11478).
    """
    return tokens_of(_size(must_read(root, list(load_map(root)["core"]))))


@dataclass(frozen=True)
class MeasureRow:
    number: int
    tier: str
    tokens: int
    #: The bytes of its default run, ``summary`` with no model lines (#12552).
    output_bytes: int


@dataclass(frozen=True)
class Measurement:
    rows: list[MeasureRow]
    unmapped: list[str]
    #: The mean route over the whole rulebook, 0 to 1.
    share: float
    hub_tokens: int
    rulebook_tokens: int
    ceiling: float
    text: str
    #: The sample's ``max_default_output_bytes``, and the pull requests over it.
    output_ceiling: int
    over: list[int]


@_reads_once
def measure(root: Path = ROOT) -> Measurement:
    """The must-read size, in tokens, of each pull request of the fixed sample.

    The sample is ``SAMPLE_RELATIVE``: ten merged pull requests and the paths
    each changed, so the figure moves only when the map or the rulebook does.
    Paths come from the file, not from ``gh``, which keeps the run offline.
    Each is routed as the default run routes it, shortlist on (without the
    diff text, which the file does not hold), and its default output is held
    to the sample's ``max_default_output_bytes`` (#12552). That output is
    ``summary`` with no model lines and no consult list built, so its consult
    line counts none: a few bytes short of a real run's.
    """
    sample = json.loads((root / SAMPLE_RELATIVE).read_text(encoding="utf-8"))
    rows: list[MeasureRow] = []
    unmapped: list[str] = []
    for pull in sample["prs"]:
        touched = Touched(tuple(pull["paths"]), None)
        result = reading_list(pull["paths"], root, with_consult=False, touched=touched)
        unmapped += result.unmapped
        output = len(summary(result, root).encode())
        rows.append(
            MeasureRow(pull["number"], result.tier, tokens_of(result.size), output)
        )
    hub = tokens_of(file_size(root, HUB))
    rulebook = tokens_of(rulebook_size(root))
    total = sum(row.tokens for row in rows)
    share = total / (len(rows) * rulebook) if rows and rulebook else 0.0
    ceiling = float(sample["max_share_of_rulebook"])
    output_ceiling = int(sample["max_default_output_bytes"])
    lines = [
        f"review route sample: {len(rows)} merged pull requests ({SAMPLE_RELATIVE})"
    ]
    lines.append(_ESTIMATE)
    lines += [
        f"#{r.number}  {r.tier}  about {r.tokens} tokens  default output {r.output_bytes} bytes"
        for r in rows
    ]
    lines += [
        f"total about {total} tokens; mean {total // max(len(rows), 1)} per review",
        f"whole {HUB}: about {hub} tokens; whole rulebook: about {rulebook} tokens",
        f"share of the whole rulebook: {share:.3f} (ceiling {ceiling:.3f})",
        f"default output ceiling: {output_ceiling} bytes",
    ]
    over = [r.number for r in rows if r.output_bytes > output_ceiling]
    text = "\n".join(lines)
    return Measurement(
        rows, unmapped, share, hub, rulebook, ceiling, text, output_ceiling, over
    )


class PrFilesError(Exception):
    """``gh`` did not list the pull request's files completely."""


def _gh(*args: str) -> subprocess.CompletedProcess[str]:
    argv = ["gh", *args]
    out = subprocess.run(argv, capture_output=True, text=True, cwd=ROOT, check=False)  # noqa: S603, S607  # "gh" resolved on PATH
    if out.returncode != 0:
        raise PrFilesError(
            f"`gh {' '.join(args[:3])}` failed: {out.stderr.strip()[:200]}"
        )
    return out


def pr_paths(number: int) -> list[str]:
    """Every path pull request *number* changes, both names of a rename.

    ``gh pr view --json files`` stops at 100 files, so the files are paged
    through ``gh api --paginate`` and the count is held to the pull request's
    ``changedFiles``: a listing that falls short is refused, never routed.
    """
    meta = json.loads(_gh("pr", "view", str(number), "--json", "changedFiles").stdout)
    jq = ".[] | [.filename, .previous_filename] | @json"
    listing = _gh(
        "api",
        f"repos/{{owner}}/{{repo}}/pulls/{number}/files",
        "--paginate",
        "--jq",
        jq,
    )
    entries = [json.loads(line) for line in listing.stdout.splitlines() if line.strip()]
    if len(entries) != meta["changedFiles"]:
        raise PrFilesError(
            f"gh listed {len(entries)} files but the pull request changes "
            f"{meta['changedFiles']}"
        )
    return [name for entry in entries for name in entry if name]


def pr_diff_and_labels(number: int) -> tuple[str | None, list[str]]:
    """The diff and label names of pull request *number* (#10026).

    A read that fails gives no diff, and the model line then says it did not
    read one and names the strongest model.
    """
    try:
        shown = _gh("pr", "diff", str(number)).stdout
        view = json.loads(_gh("pr", "view", str(number), "--json", "labels").stdout)
    except (PrFilesError, json.JSONDecodeError):
        return None, []
    return shown, [label["name"] for label in view["labels"]]


def verify_sample(root: Path = ROOT) -> list[str]:
    """Each sample entry is a merged pull request whose files are the stored ones."""
    sample = json.loads((root / SAMPLE_RELATIVE).read_text(encoding="utf-8"))
    out: list[str] = []
    for row in sample["prs"]:
        number = row["number"]
        try:
            info = json.loads(
                _gh("pr", "view", str(number), "--json", "state,changedFiles").stdout
            )
            listed = set(pr_paths(number))
        except PrFilesError as error:
            out.append(f"#{number}: {error}")
            continue
        if info["state"] != "MERGED":
            out.append(f"#{number}: state is {info['state']}, not MERGED")
        if info["changedFiles"] != row.get("changed_files"):
            out.append(
                f"#{number}: changes {info['changedFiles']} files, the sample stores {row.get('changed_files')}"
            )
        if not set(row["paths"]) <= listed:
            out.append(f"#{number}: a stored path is not among its files")
    return out


def section_texts(
    result: ReadingList, root: Path = ROOT, route: str | None = None
) -> str:
    """The text of each must-read section, under a header naming where it is:
    of every section, or of those *route* brought in."""
    blocks: list[str] = []
    for section in result.sections:
        if route is not None and route not in result.why[section].split(", "):
            continue
        where = f"{section.file}:{section.first_line}-{section.last_line}"
        body = _lines(root, section.file)[section.first_line - 1 : section.last_line]
        blocks.append("\n".join([f"=== {where}  {section.heading} ===", *body]))
    return "\n\n".join(blocks)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("revs", nargs="*", help="<base> <head>")
    parser.add_argument("--paths", nargs="+", help="route these paths instead")
    parser.add_argument("--check", action="store_true", help="validate the map")
    parser.add_argument("--pr", type=int, help="route the paths this PR changed")
    parser.add_argument(
        "--since", help="route only the paths changed since this sha (a delta review)"
    )
    parser.add_argument(
        "--print",
        action="store_true",
        dest="text",
        help="also print the text of each must-read section",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="also print the consult list and what no list holds",
    )
    parser.add_argument(
        "--no-shortlist",
        action="store_true",
        help="read every part of each route, not only those the diff names",
    )
    parser.add_argument(
        "--route",
        help="with --print, the text of this route's parts only (core: core's)",
    )
    parser.add_argument(
        "--verify-sample",
        action="store_true",
        help="check each sample entry against GitHub (merged, same files)",
    )
    parser.add_argument(
        "--measure",
        action="store_true",
        help=f"the route's tokens for the sample in {SAMPLE_RELATIVE}",
    )
    parser.add_argument(
        "--budget",
        type=int,
        help="refuse a must-read list over this many tokens (exit 3)",
    )
    args = parser.parse_args(argv)
    root = ROOT
    if args.verify_sample:
        found = verify_sample(root)
        print(
            "\n".join(found) if found else "review route sample: every entry verified"
        )
        if found:
            print("\n".join(found), file=sys.stderr)
        return 1 if found else 0
    if args.measure:
        report = measure(root)
        if report.unmapped:
            for path in report.unmapped:
                print(f"unmapped path {path!r}: {_NO_ROUTE}", file=sys.stderr)
            return 2
        print(report.text)
        if report.share > report.ceiling:
            print(
                f"the sample's share {report.share:.3f} is over the ceiling "
                f"{report.ceiling:.3f} in {SAMPLE_RELATIVE}",
                file=sys.stderr,
            )
            return 1
        if report.over:
            numbers = ", ".join(f"#{n}" for n in report.over)
            print(
                f"the default output of {numbers} is over the "
                f"max_default_output_bytes of {report.output_ceiling} in "
                f"{SAMPLE_RELATIVE}",
                file=sys.stderr,
            )
            return 1
        return 0
    if args.check:
        found = problems(root)
        print("\n".join(found) if found else check_report(root))
        return 1 if found else 0
    edited: list[Section] | None = None
    notes: list[str] = []
    lead: list[str] = []
    diff: str | None = None  # the diff the model line reads; None = not read
    labels: list[str] = []
    delta = delta_paths(root, args.since) if args.since else None
    if args.since and delta is None and not args.pr:
        print(_NO_DELTA_ALONE.format(since=args.since), file=sys.stderr)
        return 2
    if args.paths:
        paths = list(args.paths)
    elif len(args.revs) == 2:
        base, head = args.revs
        if head_is_ancestor_of_base(root, base, head):
            print(_SWAPPED, file=sys.stderr)
            return 2
        paths = changed_paths(root, base, head)
        if not paths:
            print(_NO_PATHS, file=sys.stderr)
            return 2
        shown = _git(root, "diff", "--end-of-options", f"{base}...{head}")
        diff = shown.stdout if shown.returncode == 0 else None
        rulebook = [p for p in paths if is_rulebook(load_map(root), p)]
        edited = edited_sections(root, base, head, rulebook)
        if not is_checkout(root, head):
            notes.append(_NOT_CHECKOUT)
        if MAP_RELATIVE in paths:
            notes += map_change(root, base, head)
    elif delta is not None:
        paths, diff = delta
        if args.pr:
            pr_diff, labels = pr_diff_and_labels(args.pr)
            if pr_diff is None:
                diff = None  # the read failed: the model line reads nothing
    elif args.pr:
        if args.since:
            lead.append(_NO_DELTA.format(since=args.since))
        try:
            paths = pr_paths(args.pr)
        except PrFilesError as error:
            print(f"pull request {args.pr}: {error}", file=sys.stderr)
            return 2
        if not paths:
            print(f"pull request {args.pr}: {_NO_PR_PATHS}", file=sys.stderr)
            return 2
        diff, labels = pr_diff_and_labels(args.pr)
        if len(paths) >= model_route.PR_FILES_LIMIT:
            diff = None  # the list may be cut short: read nothing as proof
    else:
        parser.error("give <base> <head>, or --paths, or --check")
    touched = None if args.no_shortlist else Touched(tuple(paths), diff)
    result = reading_list(paths, root, edited, touched=touched)
    if result.unmapped:
        for path in result.unmapped:
            print(f"unmapped path {path!r}: {_NO_ROUTE}", file=sys.stderr)
        print(f"add a route to {MAP_RELATIVE}", file=sys.stderr)
        return 2
    if args.budget is not None and tokens_of(result.size) > args.budget:
        print(size_line(result, load_map(root), args.budget))
        print(
            f"refused: the must-read list is over the budget of {args.budget} "
            "tokens. Raise --budget, or read core and open the routes by need.",
            file=sys.stderr,
        )
        return 3
    sources = {name for why in result.why.values() for name in why.split(", ")}
    if args.route is not None and args.route not in sources:
        print(
            f"--route {args.route}: no must-read part of this diff comes from it; "
            f"its parts come from {', '.join(sorted(sources))}",
            file=sys.stderr,
        )
        return 2
    print(
        (render if args.full else summary)(
            result,
            root,
            edited_known=edited is not None,
            notes=notes,
            lead=lead,
            budget_tokens=args.budget,
            model=review_model.model_lines(
                paths,
                diff,
                labels,
                rulebook=[p for p in paths if is_rulebook(load_map(root), p)],
            ),
        )
    )
    if args.text:
        print("\n---\nthe text of the must-read sections above:\n")
        print(section_texts(result, root, args.route))
    return 0


def run() -> int:
    """``main``, quiet when the reader closes the pipe (``--print | head``):
    what it read is all it wanted, so the exit is 0 (#12552)."""
    try:
        code = main()
        sys.stdout.flush()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    return code


if __name__ == "__main__":
    sys.exit(run())
