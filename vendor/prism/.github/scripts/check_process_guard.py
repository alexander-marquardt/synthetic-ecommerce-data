"""Report, per pull request, the process-surface changes no declared guard covers.

This is the Declared check of issue #10361, step 1, run as a step of the
REQUIRED ``audit-grep`` job (``.github/workflows/audit-grep.yaml``) for the
reason the docs-impact gate sits there: a new job binds nothing until branch
protection is edited. The rule lives in ``CONTRIBUTING.md`` -> "Process
improvements travel with their guard"; the registry it reads is
``scripts/process_guards.json`` and the page generated from it is
``contributing/process-guards.md``.

The decision, in full
---------------------
1. The changed paths are read from git over the range (``--diff-range``), with
   renames split, exactly as the docs-impact gate reads them. A path the diff
   DELETES is then dropped (:func:`deleted_paths`): a file that is gone has
   nothing left to guard and no row can cover it. A rename is a deletion and
   an addition, so the new path is still judged.
2. The registry is read from the checked-out tree (the pull request's head),
   and every row of it is validated (``process_guards.integrity_problems``:
   static, nothing is run). An invalid row -> exit 1, whatever changed and
   whatever the body says. That includes a row naming a file the diff deletes
   or renames: the deleted path owes no line, and the row must be edited.
3. The process surface is what the registry records plus what
   ``process_guards.surface_globs`` derives. No changed path on it -> exit 0.
4. Every surface path is a workflow file, and the zero-context diff of those
   files moves only the pin (what follows the ``@``, and a trailing comment) on
   ``uses:`` lines that already existed -> exit 0. :func:`pin_only` is the test.
5. Every surface path is covered by a SELF-GUARDED row -> exit 0. The registry
   file and its generated page (:data:`ALWAYS_OWED`) are never self-guarded: a
   change to either is judged like any other, so changing the registry is
   never by itself a pass.
6. Otherwise the body is read, and rendered only when its text holds the
   label at all (:data:`_RAW_LABEL_RE`); without it no line is declared and
   the Markdown API is not asked. Every declaration must be sound. A declaration
   is a rendered line that opens with the exact key ``Process-Guard:`` and is
   either ``Process-Guard: <id>[, <id>]``, each id naming a guard row whole,
   or ``Process-Guard: none — <reason>``: the dash, then a reason that names,
   in plain text, at least one path left by step 5 that NO guard row covers,
   and holds at least :data:`MIN_REASON_WORDS` distinct words of
   :data:`MIN_WORD_LETTERS` letters or more once those paths and the
   placeholders (:data:`PLACEHOLDER_REASONS`) are removed. A ``none`` answers
   only for the paths it names; one that answers for none is unsound. Several
   lines are allowed.
7. Every declared row must cover at least one of the paths left by step 5;
   one that covers none -> exit 1, by name. A row covers its ``covers`` and
   the test files of its own guard (``process_guards.covered_globs``).
8. Every path left by step 5 is then one of: covered (it matches a declared
   row), answered by a ``none`` line, GUARDED IN THIS DIFF, or UNCOVERED. A
   script no declaration answers for is guarded in this diff when the diff
   also adds or changes a test file (``tests/**/test_*.py``, present at the
   head) whose text names the script's path whole (:func:`tests_naming`): the
   change shipped a test and lacks only the registry row. It is counted in a
   class of its own, is never refused, and no row is written for it. Only a
   script counts (:data:`SCRIPT_SUFFIXES`): a workflow named by one test would
   be answered for on every edit. A path a guard row covers
   is never answered by ``none``: it owes that row by id. An uncovered path is
   a MEASUREMENT unless ``--enforce`` is passed: it is printed as a WARNING
   naming the path and the row ids that would cover it, and the run passes.
   With ``--enforce`` it is exit 1. Steps 2, 6 and 7 refuse in both modes:
   they are errors in what the author wrote, not a guard the registry lacks.
   A pass that rests on a ``none`` is printed as a WARNING with the reason and
   the paths it answers for. Under ``GITHUB_ACTIONS`` each warning is also a
   ``::warning`` annotation on the run, and with ``--warn-exits-advisory`` the
   exit of a run that warned is :data:`ADVISORY_EXIT_STATUS`, which
   ``scripts/preflight.sh`` renders as a WARN row with the log shown.
9. Every run prints one line opening with :data:`SUMMARY_KEY`:
   ``key=value`` fields for the mode, the branch that decided, and the counts
   (:meth:`Verdict.counts`), so the numbers can be collected from the logs.
   The decision on ``--enforce`` is taken from those numbers. A run that
   could not judge prints the line too, with the mode and
   ``branch=could-not-judge`` and no counts.

``--list-metrics`` (#11099) prints the registered ``Efficiency-Metric:`` names with
what each counts and exits 0, reading only the registry; a refused metric line
points to it.

Improvement lines (#10361 step 4), judged only when ``--pr-title-file`` is
passed (CI passes it with ``--pr-labels-file``; preflight has no title): a pull
request is an improvement when its title has type ``perf``, a label matches
``process_guards.IMPROVEMENT_LABEL_RE``, or it changes the process surface
other than by a pin. It owes ``Guard: <ref>`` (:func:`guard_ref_problem`: a
test node id, a test/gate/script path that exists, or a row id) and
``Efficiency-Metric: <name> <before> -> <after> measured-by: <command>`` with a
name the registry's ``efficiency_metrics`` lists, or ``Efficiency-Metric: none — <reason>``. A line
written wrongly refuses; a missing line refuses when the title or a label
binds, and is a warning when only the surface does. :func:`judge_improvement`
decides; one ``improvement-lines-summary:`` line is printed per run.

When the registry itself is in the diff, step 3 reads the surface from the
base of the range as well (``git show <left of range>:<registry>``) and judges
on the union, so a diff cannot take a path off the surface and change it.

A row the diff removes (#15585): when the range deletes a file of the registry's
``rows/``, the base's rows are compared with the head's
(``process_guards.removed_rows``) and each row that is gone -> exit 1, in both
modes, unless the body carries ``Process-Guard-Exception: <row id> — <reason>``
for that id, the reason held to the floor of a ``none``. A row renamed or split
with its guard and plant kept is not removed: a row id new at the head holds the
same whole ``guard`` (or ``check``) and ``plant.existing``. The lines are read
only when a row is gone or weakened; an accepted one is a WARNING.
:func:`judge_removed` decides.

A row weakened in place (#15585): whenever the registry is in the diff, each
row kept under its id is compared with itself at the base
(``process_guards.weakened_rows``): one whose ``guard`` (a self-guarded row:
``check``) or ``plant.existing`` is gone, or that is flipped to
``self_guarded``, -> exit 1 in both modes, unless the same exception line
names it. A guard row with no guard is also an invalid row.

The body is read as GitHub RENDERS it, through the docs-impact gate's reader
(imported, not copied): a line in an HTML comment, a code span, a fence, a
block quote or struck-through text is not a declaration. The recorded
renderings are ``tests/data/process_guard_rendered_bodies.json``.

What this check CANNOT see
--------------------------
* **Whether a guard bites.** Nothing here runs a plant; that is step 2 of
  #10361. Row validation is static: the test exists, can fail, is not switched
  off, and its step exists and can fail the job.
* **Whether the row guards THIS change.** ``covers`` is by path, not by hunk.
* **Whether the test that names a script exercises it.** "Guarded in this
  diff" is the path in the test's text, nothing more: a comment satisfies it.
  A test that reaches its script by joining path parts does not name it and
  is not counted.
* **Whether a ``none`` reason is true.** It is a claim a reviewer judges; the
  check only makes it visible. The efficiency ratchet counts those lines: its
  ``process-guard-none-share`` is the share of merged pull requests whose body
  declares one (:func:`declares_none`, #15584).
* **A guard swapped in place.** A kept row is compared with the base for what
  it lost, not for what it holds: one that keeps a guard and a plant, but not
  the same ones, owes no line (#15585).
* **A surface narrowed by anything but the registry's ``surface`` list.** The
  base is read for its ``surface``, the files its rows name and the rows that
  are gone or weakened, nothing more:
  a ``covers`` narrowed in the same diff and a script a workflow stops naming
  are judged on the head alone.
* **Whether a moved pin is safe.** Step 4 checks that the action named on the
  line is unchanged, not what the new version does. It reads lines, not YAML:
  a line of a ``run:`` script shaped like a pinned ``uses:`` line reads as one.

Exit status
-----------
* 0 -- nothing owed, only pins moved, every path self-guarded, or covered;
  and, without ``--enforce``, a run whose only finding is an uncovered path.
* 4 -- only with ``--warn-exits-advisory``: the run passed and printed a
  warning (a ``none``, or an uncovered path without ``--enforce``). CI does
  not pass the flag, so the step stays green.
* 1 -- an invalid registry row, an unsound declaration, a declared row that
  covers no changed path, a removed or weakened row with no exception line;
  and, with ``--enforce``, an uncovered path.
* 3 -- the check could not judge (the range did not resolve, the registry or
  the body file could not be read, the renderer was unreachable). Never
  reported as clean.
"""

from __future__ import annotations

import argparse
import dataclasses
import functools
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

# Sibling scripts, not an installed package -- the shape check_docs_impact uses.
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import process_guards  # noqa: E402  (path is set up just above)
from check_docs_impact import (  # noqa: E402
    COULD_NOT_JUDGE_EXIT_STATUS,
    DECLARATION_RE,
    REASON_PLACEHOLDER,
    GitRunner,
    could_not_judge,
    has_reason_placeholder,
    labelled_lines,
    matches_any,
    read_gate_inputs,
)
from check_review_verdict import (  # noqa: E402
    Renderer,
    Unrenderable,
    _run_gh,
    gh_renderer,
)
from working_tree_subject import read_if_present  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]

#: The key, exactly. The label is FOUND case-insensitively so that a
#: capitalisation slip is refused by name instead of silently not counting.
KEY = "Process-Guard:"
_LABEL_RE = re.compile(r"^\s*process-guard\s*:(?P<rest>.*)$", re.IGNORECASE)
#: The label anywhere in the body as written. A body without it is not
#: rendered; one that spells the label only through a Markdown escape or a
#: character entity is therefore read as declaring nothing, never as a pass.
_RAW_LABEL_RE = re.compile(r"process-guard\s*:", re.IGNORECASE)

#: The line that answers for one removed row, found and gated as the key above.
EXCEPTION_KEY = "Process-Guard-Exception:"
ROW_GONE = "the row is gone"
_EXCEPTION_LABEL_RE = re.compile(
    r"^\s*process-guard-exception\s*:(?P<rest>.*)$", re.IGNORECASE
)
_RAW_EXCEPTION_RE = re.compile(r"process-guard-exception\s*:", re.IGNORECASE)
_EXCEPTION_VALUE_RE = re.compile(r"(?P<row>\S+)\s+(?:—|–|--?)\s+(?P<reason>.+)")

#: Rendered elements whose text is quoted or withdrawn, never declared.
UNREAD_TAGS: frozenset[str] = frozenset({"blockquote", "del", "s", "strike"})

#: ``none`` on its own, or followed by anything: a ``none`` attempt, never
#: looked up as a row id.
_NONE_RE = re.compile(r"^none\b", re.IGNORECASE)

_WORD_RE = re.compile(r"[^\W_]+")

#: A ``none`` reason needs this many words once the placeholders are taken out.
#: A floor on length, not a test of truth.
MIN_REASON_WORDS = 6

#: A word of a reason counts from this many letters, and counts once.
MIN_WORD_LETTERS = 3

#: What a run that passed with a warning exits under
#: ``--warn-exits-advisory``. The same
#: slot and the same value as ``audit_grep_diff.ADVISORY_EXIT_STATUS``, which
#: ``scripts/preflight.sh`` renders as a WARN row instead of a PASS.
ADVISORY_EXIT_STATUS = 4

#: Phrases that say nothing, keyed by an example of each; they are removed from
#: a reason before its words are counted.
PLACEHOLDER_REASONS: dict[str, re.Pattern[str]] = {
    "tbd": re.compile(r"\btbd\b"),
    "todo": re.compile(r"\btodo\b"),
    "fixme": re.compile(r"\bfixme\b"),
    "later": re.compile(r"\blater\b"),
    "n/a": re.compile(r"\bn\s*/\s*a\b|\bn\.a\b"),
    "not applicable": re.compile(r"\bnot\s+applicable\b"),
    "none": re.compile(r"\bnone\b"),
    "nothing": re.compile(r"\bnothing\b"),
    "no guard": re.compile(r"\bno\s+guard\b"),
    "no": re.compile(r"\bno\b"),
    "see above": re.compile(r"\bsee\s+above\b"),
    "placeholder": re.compile(r"\bplaceholder\b"),
    "xxx": re.compile(r"\bx{2,}\b"),
}

#: Paths no self-guarded row answers for: the registry (its head file and every
#: row and metric file under ``REGISTRY_DIR``) and the page generated from it. A
#: change to any of them is a change to what the gate itself reads.
ALWAYS_OWED: frozenset[str] = frozenset(
    {process_guards.REGISTRY_PATH, process_guards.DOC_PATH}
)


def in_registry(path: str) -> bool:
    """Whether ``path`` is the registry's head file or a file under its directory."""
    return path == process_guards.REGISTRY_PATH or path.startswith(
        process_guards.REGISTRY_DIR + "/"
    )


#: What separates several row ids on one line.
_ID_SEPARATOR_RE = re.compile(r"\s*,\s*")

#: The only files the pin exemption reads.
WORKFLOW_GLOBS: tuple[str, ...] = (
    ".github/workflows/*.yaml",
    ".github/workflows/*.yml",
)

#: One ``uses:`` line with a pin: everything up to the ``@`` must survive the
#: change; the pin and a trailing comment may move.
_USES_RE = re.compile(
    r"""^(?P<head>\s*(?:-\s+)?uses:\s+)(?P<quote>["']?)(?P<action>[^@\s"'#]+)"""
    r"""@[^\s"'#]+(?P=quote)\s*(?:#.*)?$"""
)

#: The read :func:`pin_only` parses: zero context, so a hunk holds only the
#: lines that changed, and no rename detection, colour or external driver.
_PIN_DIFF = (
    "git",
    "diff",
    "--no-renames",
    "--no-color",
    "--no-ext-diff",
    "--no-textconv",
    "-U0",
)

#: The read :func:`deleted_paths` parses, split like the changed-path read.
_DELETED_DIFF = (
    "git",
    "diff",
    "--name-only",
    "--no-renames",
    "--diff-filter=D",
    "-z",
)

#: The header lines of a file whose content changed and nothing else did.
_PLAIN_HEADER_LINES = ("index ", "--- ", "+++ ")

_DESCRIPTION = (
    "Report the process-surface changes of a pull request that no self-guarded "
    "row, no declared 'Process-Guard:' row and no 'Process-Guard: none' reason "
    "covers; with --enforce, fail on them (issue #10361)."
)

#: What opens the one machine-readable line every judging run prints.
SUMMARY_KEY = "process-guard-summary:"

#: Branches that stop before the owed paths are sorted into classes, so their
#: summary carries no class counts.
_UNSORTED_BRANCHES: frozenset[str] = frozenset({"registry-invalid", "unsound"})

#: What "a surface script" ends with. Only these can be guarded in this diff.
SCRIPT_SUFFIXES: tuple[str, ...] = (".py", ".sh", ".mjs", ".js", ".ts")

#: A test file, as opposed to a helper or a recorded fixture under ``tests/``.
_TEST_FILE_RE = re.compile(r"tests/(?:[^/]+/)*test_[^/]+\.py\Z")

#: Exit 3 with this gate's name on the shared could-not-judge report.
_unknown = functools.partial(could_not_judge, "process-guard")

#: Why a path written in backticks is not read (#10858): the reader skips code.
CODE_SPAN_HINT = (
    "a path in backticks is a code span, which GitHub renders as code and this "
    "check does not read: write the path bare, without backticks"
)


#: What a ``Guard:`` path may look like (#12018). GitHub renders a bare
#: ``__tests__`` as bold, so the rendered text holds ``tests`` there.
#: The one shape a ``Guard:`` line is written in, printed by the refusal, the draft
#: and the brief (#12452): two agents lost an ``open`` on 10-18 to a line written as
#: prose. A test holds the example to the judge.
GUARD_FORM = "Guard: <path>::<Class> — <note>"
GUARD_FORM_EXAMPLE = (
    "Guard: tests/test_pr_open_11180.py — the draft keeps the binding line"
)

GUARD_PATH_FORMS_HINT = (
    "a path is read bare (a bare __tests__ directory renders as bold and is "
    "matched as the directory it was written as), in one pair of backticks, or "
    "with its underscores escaped with a backslash"
)

#: One left-to-right pass over a line as WRITTEN: a code span gives its text, a
#: backslash escape gives the escaped character. The rendered view of the same
#: line is what ``labelled_lines(..., spans=True)`` returns.
_WRITTEN_RE = re.compile(r"`([^`]*)`|\\([!-/:-@\[-`{-~])")


def read_written(text: str) -> str:
    """``text`` as GitHub shows it, for a line read as written (``pr_open``).

    The CI check reads the rendered body; ``pr_open`` reads the file. This is
    the one place that turns the second into the first for a ``Guard:`` line:
    one code-span layer and the backslash escapes go, as in the rendering.
    """
    return _WRITTEN_RE.sub(lambda m: m.group(1) or m.group(2) or "", text)


@dataclass(frozen=True)
class Declaration:
    """One rendered line opening with ``Process-Guard:``."""

    line: str
    rows: tuple[str, ...] = ()
    reason: str | None = None
    #: The owed paths a sound ``none`` line answers for: those it names that no
    #: guard row covers.
    answers: tuple[str, ...] = ()
    problem: str = ""

    @property
    def sound(self) -> bool:
        return not self.problem


@dataclass(frozen=True)
class Verdict:
    """What :func:`judge` decided, and the branch that decided it."""

    accepted: bool
    branch: str
    surface: tuple[str, ...] = ()
    owed: tuple[str, ...] = ()
    declarations: tuple[Declaration, ...] = ()
    #: Each path no declared row covers, with the row ids that would cover it.
    uncovered: tuple[tuple[str, tuple[str, ...]], ...] = ()
    #: Declared row ids that cover none of the changed paths.
    unused: tuple[str, ...] = ()
    #: The owed paths a ``none`` line answers for: named by it, covered by no row.
    unguarded: tuple[str, ...] = ()
    row_problems: tuple[str, ...] = ()
    #: Each script no declaration answers for that a test changed in the same
    #: diff names, with those tests.
    guarded: tuple[tuple[str, tuple[str, ...]], ...] = ()
    #: The complete ``Process-Guard:`` line(s) that replace the body's own and pass.
    paste: tuple[str, ...] = ()

    def counts(self) -> dict[str, int]:
        """The numbers of the summary line.

        ``covered``, ``guarded_in_diff``, ``uncovered`` and ``none`` partition
        ``owed``; ``uncovered`` is split by whether a row exists that nobody
        declared, or no row covers the path at all.
        """
        sizes = {"surface": len(self.surface), "owed": len(self.owed)}
        if self.branch in _UNSORTED_BRANCHES:
            return sizes
        undeclared = sum(1 for _path, rows in self.uncovered if rows)
        sorted_out = len(self.guarded) + len(self.uncovered) + len(self.unguarded)
        return {
            **sizes,
            "covered": len(self.owed) - sorted_out,
            "guarded_in_diff": len(self.guarded),
            "uncovered": len(self.uncovered),
            "uncovered_row_undeclared": undeclared,
            "uncovered_no_row": len(self.uncovered) - undeclared,
            "none": len(self.unguarded),
        }

    def refused(self, enforce: bool) -> bool:
        """Whether the run fails: always for what the author wrote wrongly, and
        for an uncovered path only when enforcing."""
        return not self.accepted and (enforce or self.branch != "uncovered")


def surface_paths(paths: Iterable[str], globs: Sequence[str]) -> tuple[str, ...]:
    return tuple(p for p in sorted(set(paths)) if matches_any(p, globs))


def covering(path: str, rows: Iterable[process_guards.Row]) -> tuple[str, ...]:
    """The ids of the ``rows`` that answer for ``path``: its ``covers`` or its guard test."""
    return tuple(
        str(row.get("id"))
        for row in rows
        if matches_any(path, process_guards.covered_globs(row))
    )


def owed_paths(
    surface: Iterable[str], registry: process_guards.Registry
) -> tuple[str, ...]:
    """The surface paths no self-guarded row answers for."""
    return tuple(
        path
        for path in surface
        if path in ALWAYS_OWED
        or in_registry(path)
        or not covering(path, registry.self_guarded)
    )


def _moves_only_a_pin(old: str, new: str) -> bool:
    before, after = _USES_RE.match(old), _USES_RE.match(new)
    if before is None or after is None:
        return False
    same = ("head", "quote", "action")
    return before.group(*same) == after.group(*same)


def pin_only(diff: str, files: int) -> bool:
    """Whether a zero-context ``diff`` of ``files`` files moves only pins.

    True when every one of the ``files`` files has at least one hunk, and every
    hunk replaces N ``uses:`` lines with N ``uses:`` lines that differ, pairwise
    by position, only after the ``@`` (the pin and its trailing comment). An
    added or deleted file, a mode change and a changed final newline carry
    something else, so they are never pin-only.
    """
    sections = 0
    hunks = 0
    in_header = False
    removed: list[str] = []
    added: list[str] = []

    def hunk_is_pins() -> bool:
        return len(removed) == len(added) > 0 and all(
            _moves_only_a_pin(old, new) for old, new in zip(removed, added, strict=True)
        )

    for line in diff.splitlines():
        if line.startswith("diff --git "):
            if sections and not (hunks and hunk_is_pins()):
                return False
            sections, hunks, in_header = sections + 1, 0, True
        elif line.startswith("@@"):
            if hunks and not hunk_is_pins():
                return False
            hunks, in_header = hunks + 1, False
            removed, added = [], []
        elif in_header:
            if not line.startswith(_PLAIN_HEADER_LINES):
                return False
        elif line.startswith("-"):
            removed.append(line[1:])
        elif line.startswith("+"):
            added.append(line[1:])
        else:
            return False
    return sections == files > 0 and hunks > 0 and hunk_is_pins()


def changed_tests(paths: Iterable[str], tree: Path) -> dict[str, str]:
    """The text of every test file among ``paths`` that the head still holds.

    ``paths`` are the names a revision range gives and ``tree`` is the checkout
    that is read, so a name the range deletes is absent and is dropped. Only an
    absent file is: any other ``OSError`` is raised, because a test that could
    not be read is not a test that names nothing (#8040).
    """
    found: dict[str, str] = {}
    for path in sorted(set(paths)):
        if not _TEST_FILE_RE.match(path):
            continue
        text = read_if_present(path, root=tree, errors="replace")
        if text is not None:
            found[path] = text
    return found


def tests_naming(path: str, tests: Mapping[str, str]) -> tuple[str, ...]:
    """The changed ``tests`` whose text names the script ``path`` whole.

    Empty for a path that is not a script, and a test never answers for itself.
    """
    if not path.endswith(SCRIPT_SUFFIXES):
        return ()
    return tuple(
        name
        for name, body in sorted(tests.items())
        if name != path and names_path(body, path)
    )


def names_path(reason: str, path: str) -> bool:
    """Whether ``reason`` names ``path`` whole, not as part of a longer path."""
    pattern = rf"(?<![\w./-]){re.escape(path)}(?![\w/-]|\.\w)"
    return re.search(pattern, reason) is not None


def reason_words(reason: str, named: Iterable[str] = ()) -> int:
    """How many distinct words of substance ``reason`` holds.

    The ``named`` paths and every placeholder phrase are removed first; a word
    counts once, and only at :data:`MIN_WORD_LETTERS` letters or more.
    """
    text = reason
    for path in sorted(named, key=len, reverse=True):
        text = text.replace(path, " ")
    text = text.lower()
    for placeholder in PLACEHOLDER_REASONS.values():
        text = placeholder.sub(" ", text)
    return len({w for w in _WORD_RE.findall(text) if len(w) >= MIN_WORD_LETTERS})


def _none_declaration(line: str, value: str) -> Declaration:
    parsed = DECLARATION_RE.match(value)
    if parsed is None:
        return Declaration(
            line, problem=f"'none' needs a dash and a reason: '{KEY} none — <reason>'"
        )
    if has_reason_placeholder(parsed.group("reason")):
        return Declaration(
            line,
            problem=f"replace {REASON_PLACEHOLDER} with your own reason",
        )
    return Declaration(line, reason=parsed.group("reason"))


def paste_lines(
    owed: Sequence[str],
    registry: process_guards.Registry,
    declarations: Sequence[Declaration],
    tests: Mapping[str, str] | None,
) -> tuple[str, ...]:
    """The whole ``Process-Guard:`` text that passes for ``owed``, to replace the body's.

    A sound ``none`` line that answers for a path is kept as written. Every other
    owed path (but one a test changed in this diff names) needs a row: the cover
    is greedy, in path order then registry order, taking the first row only when
    no row already chosen covers the path. That is deterministic, not the fewest
    rows, and no chosen row is unused (each was taken for a path it covers).
    A path no row covers gets a ``none`` line with a placeholder to fill in.
    """
    kept = [d for d in declarations if d.sound and d.answers]
    answered = {path for d in kept for path in d.answers}
    chosen: list[str] = []
    bare: list[str] = []
    for path in owed:
        if path in answered or tests_naming(path, tests or {}):
            continue
        rows = covering(path, registry.guards)
        if not rows:
            bare.append(path)
        elif not set(rows) & set(chosen):
            chosen.append(rows[0])
    lines = [d.line for d in kept]
    if chosen:
        lines.insert(0, f"{KEY} {', '.join(chosen)}")
    if bare:
        lines.append(f"{KEY} none — {', '.join(bare)}: <why no guard applies>")
    return tuple(lines)


def _answering(
    declaration: Declaration, owed: Sequence[str], registry: process_guards.Registry
) -> Declaration:
    """A ``none`` line judged against the owed paths: what it answers for, or why not."""
    reason = declaration.reason or ""
    named = tuple(path for path in owed if names_path(reason, path))
    words = reason_words(reason, named)
    answers = tuple(path for path in named if not covering(path, registry.guards))
    held = [(path, covering(path, registry.guards)) for path in named]
    held = [(path, rows) for path, rows in held if rows]
    if held and not answers:
        # Before the word count: a covered path is the first thing to say.
        problem = (
            "a guard row covers "
            + "; ".join(
                f"{path} is covered by row {', '.join(rows)}" for path, rows in held
            )
            + ", so 'none' cannot answer for it (declare the row instead)"
        )
        return dataclasses.replace(declaration, problem=problem)
    if words < MIN_REASON_WORDS:
        problem = (
            f"the reason has {words} word(s) that are not placeholders; "
            f"it needs at least {MIN_REASON_WORDS} distinct words of "
            f"{MIN_WORD_LETTERS} letters or more beside the paths it names "
            f"({CODE_SPAN_HINT})"
        )
        return dataclasses.replace(declaration, problem=problem)
    if not answers:
        problem = (
            "it names, in plain text, no changed path that no guard row covers, "
            "so it answers for nothing (a 'none' reason names each path it "
            "answers for; a path a guard row covers is declared by that row's id); "
            + CODE_SPAN_HINT
        )
        return dataclasses.replace(declaration, problem=problem)
    return dataclasses.replace(declaration, answers=answers)


def read_declarations(
    html: str, registry: process_guards.Registry
) -> list[Declaration]:
    """Every rendered line that opens with ``Process-Guard:``, judged."""
    guard_ids = {str(row.get("id")) for row in registry.guards}
    self_ids = {str(row.get("id")) for row in registry.self_guarded}
    found: list[Declaration] = []
    for line, rest in labelled_lines(html, _LABEL_RE, UNREAD_TAGS):
        value = rest.strip()
        if not line.startswith(KEY):
            problem = f"the key must be written exactly {KEY!r}"
        elif _NONE_RE.match(value):
            found.append(_none_declaration(line, value))
            continue
        elif not value:
            problem = "no row id in plain text (a code span is not read)"
        else:
            ids = tuple(_ID_SEPARATOR_RE.split(value))
            problem = "; ".join(
                _id_problem(row_id, guard_ids, self_ids)
                for row_id in ids
                if row_id not in guard_ids
            )
            if not problem:
                found.append(Declaration(line, rows=ids))
                continue
        found.append(Declaration(line, problem=problem))
    return found


def declares_none(html: str) -> bool:
    """Whether a rendered body declares ``Process-Guard: none``, as :func:`read_declarations` reads it.

    The efficiency ratchet's ``process-guard-none-share`` counts these (#15584).
    """
    return any(
        line.startswith(KEY) and _NONE_RE.match(rest.strip()) is not None
        for line, rest in labelled_lines(html, _LABEL_RE, UNREAD_TAGS)
    )


def _id_problem(row_id: str, guard_ids: set[str], self_ids: set[str]) -> str:
    """Why ``row_id``, which is not a guard row's whole id, cannot be declared."""
    if row_id in self_ids:
        return f"{row_id!r} is a self-guarded row: its paths owe no declaration"
    return (
        f"{row_id!r} is not a guard row of {process_guards.REGISTRY_PATH} "
        "(an id is matched whole; several are separated by commas)"
    )


def judge(
    surface: Sequence[str],
    rendered_body: str,
    registry: process_guards.Registry,
    *,
    pins_only: bool = False,
    row_problems: Sequence[str] = (),
    tests: Mapping[str, str] | None = None,
) -> Verdict:
    """The whole decision, over the changed surface paths and the rendered body.

    ``row_problems`` (the registry's validation) refuses before anything else
    is looked at. ``rendered_body`` is read only when a path is owed
    (:func:`owed_paths`) and ``pins_only`` (what :func:`pin_only` said of the
    surface's diff) does not hold. ``tests`` is the text of each test file the
    diff adds or changes (:func:`changed_tests`).
    """
    surface = tuple(surface)
    owed = owed_paths(surface, registry)
    if row_problems:
        return Verdict(
            False, "registry-invalid", surface, owed, row_problems=tuple(row_problems)
        )
    if not surface:
        return Verdict(True, "outside-surface")
    if pins_only:
        return Verdict(True, "pin-only", surface)
    if not owed:
        return Verdict(True, "self-guarded", surface)
    declarations = tuple(
        d if d.reason is None or d.problem else _answering(d, owed, registry)
        for d in read_declarations(rendered_body, registry)
    )
    if any(not d.sound for d in declarations):
        return Verdict(
            False,
            "unsound",
            surface,
            owed,
            declarations,
            paste=paste_lines(owed, registry, declarations, tests),
        )
    named = {row_id for d in declarations for row_id in d.rows}
    declared = [row for row in registry.guards if row.get("id") in named]
    unused = tuple(
        str(row.get("id"))
        for row in declared
        if not any(covering(path, [row]) for path in owed)
    )
    answered = {path for d in declarations for path in d.answers}
    unanswered = [
        path for path in owed if path not in answered and not covering(path, declared)
    ]
    guarded = tuple(
        (path, naming)
        for path in unanswered
        if (naming := tests_naming(path, tests or {}))
    )
    in_diff = {path for path, _tests in guarded}
    uncovered = tuple(
        (path, covering(path, registry.guards))
        for path in unanswered
        if path not in in_diff
    )
    unguarded = tuple(path for path in owed if path in answered)
    if unused:
        branch = "unused"
    elif uncovered:
        branch = "uncovered"
    elif unguarded:
        branch = "none"
    elif guarded and len(guarded) == len(owed):
        branch = "guarded-in-diff"
    else:
        branch = "declared"
    return Verdict(
        not (unused or uncovered),
        branch,
        surface,
        owed,
        declarations,
        uncovered,
        unused,
        unguarded,
        guarded=guarded,
        paste=paste_lines(owed, registry, declarations, tests),
    )


# ---------------------------------------------------------------------------
# Removed rows (#15585): ``Process-Guard-Exception:``
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Removed:
    """The rows a diff removes or weakens, sorted by whether the body answers for each."""

    #: Each removed row id a sound line names, with that line's reason.
    answered: tuple[tuple[str, str], ...] = ()
    #: Each row id no line answers for, with what it lost.
    unanswered: tuple[tuple[str, str], ...] = ()
    #: Each line that answers for nothing, with why.
    unsound: tuple[tuple[str, str], ...] = ()


def _exception_line(
    line: str, rest: str, removed: Mapping[str, str]
) -> tuple[str, str] | str:
    """The removed row one line names and its reason; a string is why it is unsound."""
    if problem := _keyed(line, EXCEPTION_KEY):
        return problem
    matched = _EXCEPTION_VALUE_RE.fullmatch(rest.strip())
    if matched is None:
        return f"it needs a row id, a dash and a reason: '{exception_line('<row id>')}'"
    row_id, reason = matched.group("row"), matched.group("reason")
    if row_id not in removed:
        return (
            f"{row_id!r} is no row this diff removes or weakens "
            "(one whole row id a line)"
        )
    if has_reason_placeholder(reason):
        return f"replace {REASON_PLACEHOLDER} with your own reason"
    words = reason_words(reason, [row_id])
    if words < MIN_REASON_WORDS:
        return (
            f"the reason has {words} word(s) that are not placeholders; it needs at "
            f"least {MIN_REASON_WORDS} distinct words of {MIN_WORD_LETTERS} letters "
            "or more beside the row id"
        )
    return row_id, reason


def judge_removed(removed: Mapping[str, str], rendered_body: str) -> Removed:
    """Which ``removed`` rows (id: what it lost) the body answers for, one line a row."""
    answered: dict[str, str] = {}
    unsound: list[tuple[str, str]] = []
    for line, rest in labelled_lines(rendered_body, _EXCEPTION_LABEL_RE, UNREAD_TAGS):
        found = _exception_line(line, rest, removed)
        if isinstance(found, str):
            unsound.append((line, found))
        else:
            answered[found[0]] = found[1]
    return Removed(
        tuple(answered.items()),
        tuple(item for item in removed.items() if item[0] not in answered),
        tuple(unsound),
    )


def exception_line(row_id: str) -> str:
    """The line to paste for ``row_id``; the gate refuses its placeholder reason."""
    return f"{EXCEPTION_KEY} {row_id} — {REASON_PLACEHOLDER}"


def report_removed(
    removed: Removed, lost: Mapping[str, str], read: str, warn_exits_advisory: bool
) -> int:
    """Print the removed- and weakened-row verdict; the exit status it adds."""
    for row_id, reason in removed.answered:
        how = lost.get(row_id, ROW_GONE)
        what = "removes" if how == ROW_GONE else "weakens"
        said = "" if how == ROW_GONE else f"{how}; "
        _warn(
            f"this pull request {what} guard row {row_id!r} ({said}{read}). The PR body "
            f"says: {reason!r}. Whether that is true is the reviewer's question; "
            "this check only makes it visible."
        )
    if not removed.unanswered:
        warned = bool(removed.answered) and warn_exits_advisory
        return ADVISORY_EXIT_STATUS if warned else 0
    write = sys.stderr.write
    write(
        "process-guard (#15585): this pull request removes or weakens a guard row "
        f"and its body does not say why ({read}).\n"
    )
    for row_id, how in removed.unanswered:
        if how == ROW_GONE:
            write(
                f"  removed row: {row_id!r} -- no row new at the head holds its guard "
                f"and its plant, and no sound {EXCEPTION_KEY!r} line names it.\n"
            )
        else:
            write(
                f"  weakened row: {row_id!r} -- {how} at the head, and no sound "
                f"{EXCEPTION_KEY!r} line names it.\n"
            )
    for line, problem in removed.unsound:
        write(f"  unsound line: {line!r} -- {problem}.\n")
    write(
        "  remedy: keep the row whole (its guard, its plant.existing, and not "
        "self_guarded; a rename keeps them under the new id), or add to the PR "
        "body, in plain text on a line of its own, with your own reason in place "
        f"of {REASON_PLACEHOLDER}:\n"
    )
    for row_id, _how in removed.unanswered:
        write(f"    {exception_line(row_id)}\n")
    return 1


# ---------------------------------------------------------------------------
# Improvement lines (#10361 step 4): ``Guard:`` and ``Efficiency-Metric:``
# ---------------------------------------------------------------------------

GUARD_KEY = "Guard:"
METRIC_KEY = "Efficiency-Metric:"
_GUARD_LABEL_RE = re.compile(r"^\s*guard\s*:(?P<rest>.*)$", re.IGNORECASE)
_METRIC_LABEL_RE = re.compile(r"^\s*efficiency-metric\s*:(?P<rest>.*)$", re.IGNORECASE)
#: Either label, or ``Process-Guard:``, anywhere in the body as written: only
#: such a body is sent to the renderer.
_RAW_ANY_LABEL_RE = re.compile(r"guard\s*:|efficiency-metric\s*:", re.IGNORECASE)
_METRIC_VALUE_RE = re.compile(
    r"(?P<name>\S+)\s+(?P<before>\S*\d\S*)\s*(?:->|→)\s*(?P<after>\S*\d\S*)(?P<note>\s.*)?"
)
#: A figure that was not measured (#11431): the ratchet reads these lines, and an
#: invented number there is worse than none.
_NOT_MEASURED_RE = re.compile(
    r"\b(?:estimate[ds]?|estimation|approx\w*|guess(?:ed)?|proxy|roughly|line[- ]counts?)\b|~",
    re.IGNORECASE,
)
_MEASURED_BY_RE = re.compile(r"\bmeasured-by:(?P<source>.*)$", re.IGNORECASE)
#: What ends the refs of a ``Guard:`` line; the rest is a note.
_NOTE_RE = re.compile(r"\s+(?:—|–|--)\s+")
#: Where a ``Guard:`` path may point: a test module, or a workflow. A script
#: counts only when a workflow or the local gates run it (``scripts_named``): a
#: template, CODEOWNERS, a JSON registry or a recording fails nothing. A
#: search-ui vitest file counts whole (#11541): ``scripts/mutant_run.py`` runs it.
GUARD_VITEST_GLOBS: tuple[str, ...] = (
    "search-ui/**/*.test.ts",
    "search-ui/**/*.test.tsx",
)
GUARD_TEST_GLOBS: tuple[str, ...] = (
    "tests/**/test_*.py",
    "packages/**/tests/**/test_*.py",
    *GUARD_VITEST_GLOBS,
)
GUARD_WORKFLOW_GLOBS: tuple[str, ...] = (
    ".github/workflows/*.yaml",
    ".github/workflows/*.yml",
)
IMPROVEMENT_SUMMARY_KEY = "improvement-lines-summary:"
#: What a refusal of an ``Efficiency-Metric:`` line tells the author to run.
LIST_METRICS_FLAG = "--list-metrics"
LIST_METRICS_COMMAND = (
    f"python3 .github/scripts/check_process_guard.py {LIST_METRICS_FLAG}"
)


@dataclass(frozen=True)
class Improvement:
    """What the improvement lines of one pull request came to."""

    #: Why it is an improvement; empty when it is not one.
    reasons: tuple[str, ...]
    #: The title or a label says so, so a missing line refuses.
    binding: bool
    #: ``named``, ``none``, ``missing``, ``unsound`` or ``not-owed``, per line kind.
    guard: str = "not-owed"
    metric: str = "not-owed"
    problems: tuple[str, ...] = ()

    @property
    def missing(self) -> tuple[str, ...]:
        return tuple(
            key
            for key, state in ((GUARD_KEY, self.guard), (METRIC_KEY, self.metric))
            if state == "missing"
        )

    @property
    def refused(self) -> bool:
        return bool(self.problems) or (self.binding and bool(self.missing))


def _as_written(tree: Path, path: str) -> str:
    """``path`` with each directory GitHub rendered bold put back (#12018).

    ``search-ui/src/__tests__/x.test.tsx`` written bare renders as
    ``search-ui/src/tests/x.test.tsx``. A segment that names nothing is tried as
    ``__segment__``; a segment that is neither leaves the path as written, and a
    real ``tests/`` directory is tried first, so it is never rewritten.
    """
    here = tree
    restored: list[str] = []
    for segment in path.split("/"):
        for candidate in (segment, f"__{segment}__"):
            if segment and (here / candidate).exists():
                restored.append(candidate)
                here = here / candidate
                break
        else:
            return path
    return "/".join(restored)


#: How long one ``git`` read of the tree a refusal names may take, in seconds.
_TREE_GIT_TIMEOUT_SECONDS = 10


def _tree_git(tree: Path, *args: str) -> str:
    """``git -C tree <args>``'s stdout, stripped; empty when git cannot say.

    Called from a git hook, a ``GIT_*`` variable names the caller's repository, so
    none reaches the read: it is of ``tree`` alone.
    """
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        done = subprocess.run(  # noqa: S603  # "git" is a fixed literal; `tree` is a path, `args` are literals from tree_named
            ["git", "-C", str(tree), *args],  # noqa: S607  # "git" resolved on PATH, as CI runs it
            capture_output=True,
            text=True,
            check=False,
            env=env,
            timeout=_TREE_GIT_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def tree_named(tree: Path) -> str:
    """``tree`` as a refusal names it: its path, then ``at <HEAD short sha> (<branch>)`` (#15153).

    A path refused in one tree may be in another (the tool clone's ``pr_open.py`` read
    its own checkout, not the PR's clone), so the refusal says which tree it read and
    at which commit. A detached ``HEAD`` is ``(detached HEAD)``; a tree git cannot
    read is its path alone.
    """
    sha = _tree_git(tree, "rev-parse", "--short", "HEAD")
    if not sha:
        return str(tree)
    branch = _tree_git(tree, "branch", "--show-current") or "detached HEAD"
    return f"{tree} at {sha} ({branch})"


def guard_ref_problem(
    ref: str, tree: Path, row_ids: Iterable[str], run_scripts: Iterable[str] = ()
) -> str:
    """Why ``ref`` names no guard in ``tree``; empty when it does.

    A guard is a registry row id, a test module, a workflow, or one of
    ``run_scripts`` (the scripts a workflow or the local gates run).
    """
    if ref in set(row_ids):
        return ""
    path, _, test = ref.partition("::")
    if path.startswith("/") or ".." in path.split("/"):
        return f"{ref!r} is not a path inside the repository"
    path = _as_written(tree, path)
    if not (tree / path).is_file():
        return (
            f"{ref!r} names no file in {tree_named(tree)} and no registry row id "
            f"({GUARD_PATH_FORMS_HINT})"
        )
    if not (
        matches_any(path, (*GUARD_TEST_GLOBS, *GUARD_WORKFLOW_GLOBS))
        or (path.endswith(SCRIPT_SUFFIXES) and path in set(run_scripts))
    ):
        return (
            f"{ref!r} is not a test, a workflow or a script a gate runs "
            f"({', '.join((*GUARD_TEST_GLOBS, *GUARD_WORKFLOW_GLOBS))}, or a "
            "script a workflow or the local gates name)"
        )
    name = re.split(r"::|\[", test, maxsplit=1)[0]
    if name and matches_any(path, GUARD_VITEST_GLOBS):
        return f"{ref!r}: a vitest guard is the whole file; name {path} alone"
    text = read_if_present(tree / path) or ""
    if name and not re.search(
        rf"^\s*(?:async\s+)?(?:def|class)\s+{re.escape(name)}\b", text, re.MULTILINE
    ):
        return f"{path} defines no {name!r}"
    return ""


def _keyed(line: str, key: str) -> str:
    return "" if line.startswith(key) else f"{line!r}: the key is {key!r}, exactly"


def _none_problem(rest: str, key: str) -> str | None:
    """``None`` when ``rest`` is no ``none`` line; else why it is unsound, or ``""``."""
    rest = rest.strip()
    if not _NONE_RE.match(rest):
        return None
    matched = DECLARATION_RE.match(rest)
    if matched is None:
        return f"{key} none needs a dash and a reason: '{key} none — <reason>'"
    if reason_words(matched.group("reason")) < MIN_REASON_WORDS:
        return (
            f"{key} none — {matched.group('reason')!r} holds fewer than "
            f"{MIN_REASON_WORDS} distinct words of substance"
        )
    return ""


def _guard_line(
    line: str,
    rest: str,
    tree: Path,
    row_ids: Sequence[str],
    binding: bool,
    run_scripts: frozenset[str] = frozenset(),
) -> tuple[str, list[str]]:
    """The state one ``Guard:`` line gives, and its problems."""
    if problem := _keyed(line, GUARD_KEY):
        return "unsound", [problem]
    none = _none_problem(rest, GUARD_KEY)
    if none:
        return "unsound", [none]
    if none is not None and binding:
        return "none", [
            f"{line!r}: a pull request its title or a label marks as an "
            "improvement names its guard; 'none' is not accepted"
        ]
    if none is not None:
        return "none", []
    refs = [
        ref.strip() for ref in _NOTE_RE.split(rest.strip(), maxsplit=1)[0].split(",")
    ]
    if not any(refs):
        return "unsound", [
            _with_example(f"{line!r} names nothing: {GUARD_PATH_FORMS_HINT}")
        ]
    problems = [
        f"{ref!r} is one reference per comma. {guard_form_help()}"
        if len(ref.split()) > 1
        else guard_ref_problem(ref, tree, row_ids, run_scripts)
        for ref in refs
    ]
    problems = [_with_example(problem) for problem in problems if problem]
    return ("unsound" if problems else "named"), problems


def _with_example(problem: str) -> str:
    """``problem`` with one accepted ``Guard:`` line after it (#11552).

    A refusal that names only what is wrong leaves the writer to guess the shape; the
    one-reference refusal already prints the form and the example, so it is left as is.
    """
    if GUARD_FORM_EXAMPLE in problem:
        return problem
    return f"{problem} (an accepted line, for example: {GUARD_FORM_EXAMPLE})"


def guard_form_help() -> str:
    """The accepted ``Guard:`` form with a worked example (#12452)."""
    return (
        f"the accepted form is `{GUARD_FORM}`: a reference is a path with an optional "
        "::<Class or test> and holds no space, no prose and no `and`; several "
        "references are separated by commas; the explanation of what fails goes "
        "after ' — ' on the same line, or in the next paragraph. "
        f"Example: {GUARD_FORM_EXAMPLE}"
    )


def metric_forms_help(known: Iterable[str]) -> str:
    """Both accepted ``Efficiency-Metric:`` forms, one worked example each (#11431).

    Shown with every refusal of a metric line: an author who sees only "digits
    wanted" invents digits, and the ``none`` form is the honest answer when the
    change moves no measured cost. The examples are held to the judge by a test.
    """
    name = sorted(known)[0] if known else "<name>"
    return (
        "the two accepted forms are:\n"
        f"    {METRIC_KEY} <name> <before> -> <after> measured-by: <command>\n"
        f"      example: {METRIC_KEY} {name} 3 -> 1 measured-by: python3 scripts/x.py\n"
        f"    {METRIC_KEY} none — <reason>\n"
        f"      example: {METRIC_KEY} none — the change rewords one refusal message "
        "and moves no measured cost\n"
        "    Both figures must be MEASURED, and the command that printed them is "
        "mandatory: an estimate, a proxy, a line count or a figure with no "
        "measured-by: clause is refused. Write the none form when nothing was measured"
    )


def _metric_line(line: str, rest: str, known: frozenset[str]) -> tuple[str, list[str]]:
    """The state one ``Efficiency-Metric:`` line gives, and its problems."""
    if problem := _keyed(line, METRIC_KEY):
        return "unsound", [problem]
    none = _none_problem(rest, METRIC_KEY)
    if none is not None:
        return ("unsound", [none]) if none else ("none", [])
    forms = metric_forms_help(known)
    matched = _METRIC_VALUE_RE.fullmatch(rest.strip())
    if matched is None:
        return "unsound", [
            f"{line!r} is not '{METRIC_KEY} <name> <before> -> <after>' "
            f"with a digit in each value ({CODE_SPAN_HINT}); {forms}"
        ]
    if matched.group("name") not in known:
        return "unsound", [
            f"{matched.group('name')!r} is no known metric: "
            f"{', '.join(sorted(known))}; {forms}"
        ]
    note = matched.group("note") or ""
    source = _MEASURED_BY_RE.search(note)
    if _NOT_MEASURED_RE.search(rest) or (source and not source.group("source").strip()):
        return "unsound", [
            f"{line!r} gives a figure that was not measured (an estimate, a line count, or a "
            f"measured-by: with no command); {forms}"
        ]
    if source is None:
        return "unsound", [
            f"{line!r} gives a figure with no measured-by: clause: end the line with "
            f"'measured-by: <the command that printed the figures>' (#11466), or write "
            f"'{METRIC_KEY} none — <reason>' when nothing was measured; {forms}"
        ]
    return "named", []


def _fold(states: list[str]) -> str:
    """One state from the states of several lines: any unsound wins, then named."""
    for state in ("unsound", "named", "none"):
        if state in states:
            return state
    return "missing"


def judge_improvement(
    reasons: Sequence[str],
    binding: bool,
    rendered_body: str,
    registry: process_guards.Registry,
    tree: Path,
) -> Improvement:
    """Judge the ``Guard:`` and ``Efficiency-Metric:`` lines of a pull request.

    A line that is PRESENT is judged whatever the reasons, so the pull-request run
    refuses what the merge-group run would: the title, the labels and the diff
    decide only what a MISSING line costs, never whether a wrong one is read
    (#11184). A pull request that is no improvement owes no line, so its lines
    give only problems and its guard and metric stay ``not-owed``.
    """
    row_ids = [str(row.get("id")) for row in registry.rows]
    run_scripts = process_guards.scripts_run(registry, tree)
    problems: list[str] = []
    guards: list[str] = []
    for line, rest in labelled_lines(
        rendered_body, _GUARD_LABEL_RE, UNREAD_TAGS, spans=True
    ):
        state, found = _guard_line(line, rest, tree, row_ids, binding, run_scripts)
        guards.append(state)
        problems += found
    metrics: list[str] = []
    for line, rest in labelled_lines(rendered_body, _METRIC_LABEL_RE, UNREAD_TAGS):
        state, found = _metric_line(line, rest, registry.metric_names)
        metrics.append(state)
        problems += found
    if not reasons:
        return Improvement((), False, problems=tuple(problems))
    return Improvement(
        tuple(reasons), binding, _fold(guards), _fold(metrics), tuple(problems)
    )


def improvement_summary(improvement: Improvement) -> str:
    """The one line a log collector reads for the improvement lines."""
    reasons = ",".join(r.replace(" ", "-") for r in improvement.reasons) or "none"
    return (
        f"{IMPROVEMENT_SUMMARY_KEY} reasons={reasons} binding="
        f"{str(improvement.binding).lower()} guard={improvement.guard} "
        f"metric={improvement.metric}"
    )


def report_improvement(improvement: Improvement, warn_exits_advisory: bool) -> int:
    """Print the improvement verdict; the exit status it adds to the run."""
    print(improvement_summary(improvement))
    if not improvement.reasons and not improvement.problems:
        return 0
    why = "; ".join(improvement.reasons) or "not marked as one"
    remedy = (
        f"add '{GUARD_KEY} <test node id, test module, workflow, script a workflow "
        "or the pre-push gate runs, or row id>' "
        f"and '{METRIC_KEY} <name> <before> -> <after> measured-by: <command>' (or "
        f"'{METRIC_KEY} none — <reason>') to the PR body, in plain text on lines "
        f"of their own. Names and refs: {process_guards.DOC_PATH}, section 'What "
        "an improvement pull request owes'."
    )
    if improvement.refused:
        write = sys.stderr.write
        write(
            f"improvement-lines (#10361): this pull request is an improvement ({why}); "
            "a line it carries must be sound whatever it is.\n"
        )
        for problem in improvement.problems:
            write(f"  unsound line: {problem}.\n")
        for key in improvement.missing if improvement.binding else ():
            write(f"  missing: a '{key}' line.\n")
        write(f"  remedy: {remedy}\n")
        if improvement.metric in ("unsound", "missing"):
            write(f"  metric names and what each counts: {LIST_METRICS_COMMAND}\n")
        return 1
    if improvement.missing:
        _warn(
            f"this pull request is an improvement ({why}) and its body lacks "
            f"{' and '.join(improvement.missing)}: {remedy}"
        )
        return ADVISORY_EXIT_STATUS if warn_exits_advisory else 0
    print(
        f"improvement-lines: an improvement ({why}); guard {improvement.guard}, "
        f"metric {improvement.metric}. This green says each named guard exists, "
        "not that it fails when the improvement regresses."
    )
    return 0


def _improvement_reasons(
    flags: argparse.Namespace, surface_changed: bool
) -> tuple[tuple[str, ...], bool] | str:
    """Why the pull request is an improvement, and whether that binds.

    Read from ``--pr-title-file`` and ``--pr-labels-file`` (one label a line);
    without a title file the lines are not judged and the reasons are empty.
    A string is why a file could not be read.
    """
    if flags.pr_title_file is None:
        return (), False
    try:
        title = Path(flags.pr_title_file).read_text(encoding="utf-8")
        labels = (
            Path(flags.pr_labels_file).read_text(encoding="utf-8").splitlines()
            if flags.pr_labels_file
            else []
        )
    except OSError as error:
        return f"the title or labels file could not be read ({error})"
    named = process_guards.improvement_reasons(title, labels)
    surface = ("process-surface change",) if surface_changed else ()
    return (*named, *surface), bool(named)


def _mode(enforce: bool) -> str:
    return "enforce" if enforce else "advisory"


def summary_line(verdict: Verdict, enforce: bool) -> str:
    """The one line a log collector reads: ``key=value`` fields, space-separated."""
    fields: dict[str, object] = {
        "mode": _mode(enforce),
        "branch": verdict.branch,
        **verdict.counts(),
    }
    return f"{SUMMARY_KEY} " + " ".join(
        f"{key}={value}" for key, value in fields.items()
    )


def _warn(warning: str) -> None:
    print(f"process-guard: WARNING -- {warning}")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        # The log of a green step is opened by nobody; an annotation is shown
        # on the run and on the pull request's checks. One line: a workflow
        # command ends at the first newline.
        print(f"::warning title=process-guard::{' '.join(warning.split())}")


def example_none_line(path: str) -> str:
    """The ``none`` shape for a path no guard row covers, placeholder reason (#10049).

    The reason is a claim the author states, so the printed line carries none
    the gate accepts: :func:`judge` refuses :data:`REASON_PLACEHOLDER`. A real sentence in its place passes.
    """
    return f"{KEY} none — {path}: {REASON_PLACEHOLDER}"


def example_lines(verdict: Verdict) -> list[str]:
    """One accepted line per uncovered path, built from the path and its rows."""
    return [
        f"{KEY} {', '.join(candidates)}" if candidates else example_none_line(path)
        for path, candidates in verdict.uncovered
    ]


def _refuse(verdict: Verdict, read: str) -> int:
    write = sys.stderr.write
    if verdict.row_problems:
        write(
            f"process-guard (#10361): {process_guards.REGISTRY_PATH} holds a row "
            f"that is not a guard ({read}).\n"
        )
    else:
        shown = ", ".join(verdict.owed[:8]) + (" …" if len(verdict.owed) > 8 else "")
        write(
            "process-guard (#10361): this pull request changes the process surface "
            f"and its changes are not all covered by a declared guard ({read}).\n"
            f"  process-surface changes owing a guard: {shown}\n"
        )
    for problem in verdict.row_problems:
        write(f"  invalid registry row: {problem}.\n")
    for declaration in verdict.declarations:
        if not declaration.sound:
            write(
                f"  unsound declaration: {declaration.line!r} -- {declaration.problem}.\n"
            )
    shown_paths = ", ".join(verdict.owed[:8]) + (" …" if len(verdict.owed) > 8 else "")
    uncovered = ", ".join(path for path, _ in verdict.uncovered[:8])
    # What to do instead: a path still owes a row, so list one; else just drop it.
    instead = f", or list a row that covers {uncovered}" if uncovered else ""
    for row_id in verdict.unused:
        write(
            f"  declared row {row_id!r} covers none of the changed paths "
            f"({shown_paths}), so it says nothing about this change: remove "
            f"{row_id!r} from your {KEY.rstrip(':')} line{instead}.\n"
        )
    for path, candidates in verdict.uncovered:
        would = (
            f"rows whose 'covers' match it: {', '.join(candidates)}"
            if candidates
            else "no row covers it"
        )
        write(f"  not covered: {path} -- {would}.\n")
    if verdict.paste:
        write("  replace your Process-Guard line(s) with:\n")
        for line in verdict.paste:
            write(f"    {line}\n")
    if verdict.row_problems:
        write(
            f"  remedy: fix the row(s) in {process_guards.REGISTRY_PATH}; every "
            "row is validated on every run, whatever the diff touches.\n"
        )
    else:
        write(
            f"  remedy: add a line to the PR body, in plain text on its own line, "
            f"reading '{KEY} <row id>' for each guard row that covers a changed "
            f"path (add the row to {process_guards.REGISTRY_PATH} when this change "
            "ships its guard, then run: python3 scripts/process_guards.py --write), "
            f"OR, for a path no row covers, '{KEY} none — <the path, and why no "
            f"guard applies>' with a reason of at least {MIN_REASON_WORDS} distinct "
            f"words beside the path (a reason holding {REASON_PLACEHOLDER} is refused: replace it). Rows: {process_guards.DOC_PATH}. Editing "
            "the body re-runs this check.\n"
        )
    for line in example_lines(verdict):
        label = (
            "shape (state your own reason)"
            if f"{KEY} none" in line
            else "accepted line"
        )
        write(f"  {label}: {line}\n")
    write(
        "  rule: CONTRIBUTING.md -> 'Process improvements travel with their guard'.\n"
    )
    return 1


def deleted_paths(rev_range: str, run: GitRunner) -> set[str] | str:
    """The paths ``rev_range`` deletes; a string is why they could not be read."""
    code, stdout, stderr = run([*_DELETED_DIFF, rev_range])
    if code != 0:
        return f"git diff of the deletions failed ({stderr.strip() or code})"
    return {path for path in stdout.split("\0") if path}


def _base_registry(
    run: GitRunner, diff_range: str
) -> process_guards.Registry | str | None:
    """The registry at the left of ``diff_range``; ``None`` when it holds none.

    A string is why it could not be read, which the caller reports as
    could-not-judge: a base surface that cannot be read is not an empty one.
    """
    base = re.split(r"\.{2,3}", diff_range, maxsplit=1)[0] or "HEAD"
    path = process_guards.REGISTRY_PATH
    code, listed, stderr = run(["git", "ls-tree", "--name-only", base, "--", path])
    if code != 0:
        return f"git ls-tree of {base} failed ({stderr.strip() or code})"
    if not listed.strip():
        return None
    code, text, stderr = run(["git", "show", f"{base}:{path}"])
    if code != 0:
        return f"git show of {base}:{path} failed ({stderr.strip() or code})"
    directory = process_guards.REGISTRY_DIR
    code, listed, stderr = run(
        ["git", "ls-tree", "-r", "--name-only", base, "--", directory]
    )
    if code != 0:
        return f"git ls-tree of {base}:{directory} failed ({stderr.strip() or code})"
    # A path outside rows/ and metrics/ (or a fake that lists the head file) is
    # not a row; the order is the reader's, by file stem.
    wanted = {
        f"{directory}/{process_guards.ROWS_SUBDIR}/": "id",
        f"{directory}/{process_guards.METRICS_SUBDIR}/": "name",
    }
    found: dict[str, list[process_guards.Row]] = {key: [] for key in wanted.values()}
    for name in sorted(n for n in listed.splitlines() if n.endswith(".json")):
        key = next((k for prefix, k in wanted.items() if name.startswith(prefix)), "")
        if not key:
            continue
        code, text_file, stderr = run(["git", "show", f"{base}:{name}"])
        if code != 0:
            return f"git show of {base}:{name} failed ({stderr.strip() or code})"
        try:
            parsed = json.loads(text_file)
        except ValueError as error:
            return f"the registry at the base could not be read ({name}: {error})"
        if not isinstance(parsed, dict):
            return f"the registry at the base could not be read ({name}: not an object)"
        found[key].append(parsed)
    rows = sorted(found["id"], key=lambda row: str(row.get("id")))
    metrics = sorted(found["name"], key=lambda metric: str(metric.get("name")))
    try:
        return process_guards.parse_registry(
            text, Path(f"{base}:{path}"), rows, metrics
        )
    except process_guards.RegistryUnreadable as error:
        return f"the registry at the base could not be read ({error})"


def list_metrics(root: Path | None) -> int:
    """Print each registered metric name, what it counts and where it is measured."""
    path = (root if root is not None else REPO_ROOT) / process_guards.REGISTRY_PATH
    try:
        registry = process_guards.load_registry(path)
    except process_guards.RegistryUnreadable as error:
        return _unknown(f"the registry could not be read ({error})")
    for metric in registry.metrics:
        print(f"{metric['name']}: {metric['means']}; measured by {metric['source']}")
    return 0


def main(
    argv: list[str] | None = None,
    *,
    run: GitRunner | None = None,
    render: Renderer | None = None,
    root: Path | None = None,
) -> int:
    own = argparse.ArgumentParser(add_help=False)
    own.add_argument(
        "--warn-exits-advisory",
        action="store_true",
        help=f"Exit {ADVISORY_EXIT_STATUS}, not 0, when the run passes with a warning.",
    )
    own.add_argument(
        "--enforce",
        action="store_true",
        help="Fail on a path no declared guard covers; without it that is a warning.",
    )
    own.add_argument(
        "--pr-title-file",
        help="The PR title; when given, an improvement's Guard: and "
        "Efficiency-Metric: lines are judged (#10361 step 4).",
    )
    own.add_argument("--pr-labels-file", help="The PR's labels, one a line.")
    own.add_argument(
        LIST_METRICS_FLAG,
        action="store_true",
        help="Print the registered Efficiency-Metric names, one a line with what "
        "each counts, and exit; no range or body is read.",
    )
    flags, rest = own.parse_known_args(argv)
    if flags.list_metrics:
        return list_metrics(root)
    code = _judge(flags, rest, run, render, root)
    if code == COULD_NOT_JUDGE_EXIT_STATUS:
        # No verdict holds counts, and a collector that counts runs still
        # needs the line: an outage would otherwise read as fewer pull requests.
        print(f"{SUMMARY_KEY} mode={_mode(flags.enforce)} branch=could-not-judge")
    return code


def _judge(
    flags: argparse.Namespace,
    argv: list[str],
    run: GitRunner | None,
    render: Renderer | None,
    root: Path | None,
) -> int:
    inputs = read_gate_inputs("process-guard", _DESCRIPTION, argv, run, root)
    if isinstance(inputs, int):
        return inputs
    args, runner, tree, paths = inputs
    # read_gate_inputs has already refused a range that opens with a dash.
    deleted = deleted_paths(args.diff_range, runner)
    if isinstance(deleted, str):
        return _unknown(deleted)
    gone = f", {len(deleted)} of them deleted," if deleted else ""
    read = f"read {len(set(paths))} changed path(s){gone} over {args.diff_range}"

    try:
        registry = process_guards.load_registry(tree / process_guards.REGISTRY_PATH)
    except process_guards.RegistryUnreadable as error:
        return _unknown(f"the registry could not be read ({error})")
    row_problems = process_guards.layout_problems(
        registry
    ) + process_guards.integrity_problems(registry.rows, tree)
    globs = process_guards.surface_globs(registry, tree)
    #: Each row the diff removes or weakens, with what it lost (#15585).
    removed: dict[str, str] = {}
    if any(in_registry(path) for path in paths):
        # The diff edits the surface it is judged on, so the base's counts too.
        base = _base_registry(runner, args.diff_range)
        if isinstance(base, str):
            return _unknown(base)
        if base is not None:
            base_named = sorted(process_guards.named_files(base.rows))
            globs = (*globs, *base.surface, *base_named)
            gone_rows = process_guards.removed_rows(base, registry, deleted)
            removed = dict.fromkeys(gone_rows, ROW_GONE)
            removed.update(process_guards.weakened_rows(base, registry))
    surface = surface_paths((p for p in paths if p not in deleted), globs)
    owed = owed_paths(surface, registry)

    judges_lines = flags.pr_title_file is not None
    pins_only = False
    if (
        (owed or (surface and judges_lines))
        and not row_problems
        and all(matches_any(path, WORKFLOW_GLOBS) for path in surface)
    ):
        # changed_paths has already refused a range that opens with a dash.
        code, diff, stderr = runner([*_PIN_DIFF, args.diff_range, "--", *surface])
        if code != 0:
            return _unknown(
                f"git diff of the workflow changes failed ({stderr.strip() or code})"
            )
        pins_only = pin_only(diff, len(surface))
    reasons = _improvement_reasons(flags, bool(surface) and not pins_only)
    if isinstance(reasons, str):
        return _unknown(reasons)

    html = ""
    if (owed and not pins_only and not row_problems) or judges_lines or removed:
        body_path = Path(args.pr_body_file)
        if not body_path.is_file():
            return _unknown(f"the body file {body_path} does not exist")
        body = body_path.read_text(encoding="utf-8", errors="replace")
        try:
            # A body without a label cannot render a line that carries it, so
            # it is read as declaring nothing and the Markdown API is not asked:
            # this step runs on most pull requests and an outage must not cost
            # each of them a could-not-judge.
            if _RAW_ANY_LABEL_RE.search(body) or (
                removed and _RAW_EXCEPTION_RE.search(body)
            ):
                renderer = render if render is not None else gh_renderer(_run_gh)
                html = renderer(body)
        except Unrenderable as error:
            return _unknown(
                f"the body could not be rendered ({error}); the declaration is "
                "read from what GitHub renders, and this check will not guess it"
            )

    try:
        tests = changed_tests(paths, tree)
    except OSError as error:
        return _unknown(f"a changed test file could not be read ({error})")
    verdict = judge(
        surface,
        html,
        registry,
        pins_only=pins_only and bool(owed),
        row_problems=row_problems,
        tests=tests,
    )
    codes = [
        _report(verdict, flags, read),
        report_removed(
            judge_removed(removed, html), removed, read, flags.warn_exits_advisory
        ),
    ]
    if judges_lines:
        improvement = judge_improvement(*reasons, html, registry, tree)
        codes.append(report_improvement(improvement, flags.warn_exits_advisory))
    # A refusal from any wins, then a warning, then a pass.
    return next((c for c in (1, ADVISORY_EXIT_STATUS) if c in codes), 0)


def _report(verdict: Verdict, flags: argparse.Namespace, read: str) -> int:
    """Print the process-guard verdict; its exit status."""
    count = f"{len(verdict.surface)} process-surface change(s)"
    print(summary_line(verdict, flags.enforce))
    if verdict.refused(flags.enforce):
        return _refuse(verdict, read)
    if verdict.branch == "outside-surface":
        print(f"process-guard: no process-surface change ({read}), so nothing is owed.")
        return 0
    if verdict.branch == "pin-only":
        print(
            f"process-guard: {len(verdict.surface)} workflow file(s) change only "
            f"the pin on existing 'uses:' lines ({read}), so nothing is owed. "
            "This green says the action named on each line is unchanged, not "
            "that the new pin is safe."
        )
        return 0
    if verdict.branch == "self-guarded":
        print(
            f"process-guard: {count} ({read}), every one covered by a "
            "self-guarded row, whose own check fails when the file is wrong, so "
            "nothing is owed."
        )
        return 0
    rows = ", ".join(sorted({row for d in verdict.declarations for row in d.rows}))
    of_owed = f"of {len(verdict.owed)} process-surface change(s) that owe a guard"
    if verdict.uncovered:
        named = "; ".join(
            f"{path} ("
            + (
                f"rows that cover it: {', '.join(would)}"
                if would
                else "no row covers it"
            )
            + ")"
            for path, would in verdict.uncovered
        )
        _warn(
            f"{len(verdict.uncovered)} {of_owed} name NO GUARD ROW: {named} "
            f"({read}). This run measures and does not refuse. To answer it, add "
            f"'{KEY} <row id>' to the PR body for a row that covers the path, or "
            f"'{KEY} none — <the path, and why no guard applies>' for a path no "
            f"row covers. Rows: {process_guards.DOC_PATH}."
        )
    if verdict.unguarded:
        reasons = "; ".join(repr(d.reason) for d in verdict.declarations if d.reason)
        _warn(
            f"{len(verdict.unguarded)} {of_owed} ship "
            f"with NO GUARD: {', '.join(verdict.unguarded)} ({read}). "
            f"The PR body says: {reasons}. Whether that is "
            "true is the reviewer's question; this check only makes it visible."
            + (f" Rows also declared: {rows}." if rows else "")
        )
    if verdict.guarded:
        named = "; ".join(
            f"{path} (named by {', '.join(tests)})" for path, tests in verdict.guarded
        )
        print(
            f"process-guard: {len(verdict.guarded)} {of_owed} guarded in this "
            f"diff: {named}. A test this diff adds or changes names the script, "
            "and no registry row covers it; none is written here. This says the "
            "test's text names the path, not that the test exercises the script."
        )
    if verdict.uncovered or verdict.unguarded:
        return ADVISORY_EXIT_STATUS if flags.warn_exits_advisory else 0
    if rows:
        rest = "every other one" if verdict.guarded else "every one"
        print(
            f"process-guard: {count} ({read}); {rest} is self-guarded or matches "
            f"the 'covers' of a declared row: {rows}. This green says a valid guard "
            "row covers each path, not that the guard was seen to fail under a plant."
        )
    return 0


if __name__ == "__main__":  # pragma: no cover - thin CLI wrapper
    sys.exit(main())
