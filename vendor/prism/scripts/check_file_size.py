#!/usr/bin/env python3
"""Refuse a source or docs file that grows past the line or byte cap (#10021, #10104).

Every file the gate measures (:data:`SCOPE`, ``MEASURED_SUFFIXES``) may hold
at most the cap's number of lines. The cap is the one number checked in, in
``scripts/file_size_cap.txt``. Why it is that number, and what the gate cannot
see, are documented once in Docs: file-size-budget; this
docstring states what the CHECK does.

The one rule
------------
A measured file that is over the cap may not have more lines than it had at
the merge base of ``--base`` and ``HEAD``. A file that is new counts as zero
there, so a new file over the cap and a file the change pushed across the cap
are both growth. A file that was over the cap at the merge base and did not
grow passes: the base already held it.

No line in the pull-request body clears a file's growth (#15405). A change
that adds lines to an over-cap file moves at least as many out of it, into a
new module, in the same change. Until 2026-11-13 the body's
``File-Size-Exception: `<path>` - <reason>`` waived it, and
``scripts/file_size_lines.py`` wrote that line from the diff: 200 or more
merged PRs in one week carried one, so the cap held nothing. The gate no
longer reads a path's line, and the writer no longer writes one.

``File-Size-Exception`` stays for a cap target only (:func:`policy_target`):
a cap higher than the merge base's needs ``File-Size-Exception: cap -
<reason>``, a choice the maintainer makes. The body is read as GitHub RENDERS
it, through the reader of the docs-impact gate
(``.github/scripts/check_docs_impact.py``), so a line in an HTML comment or a
fenced block is not a declaration. It is rendered only when a cap target grew
and the body holds the label at all (a spent REST quota refuses the render,
#11059). With no ``--pr-body-file`` such a growth is refused: nothing declared
it. A raised cap's line ends in ``(say why)``, for its author to replace.

No per-file number is checked in (#10271). A list that every growing or
shrinking change edited made two queued pull requests conflict on neighbouring
lines; the merge base already records each file's size, and a second change
is measured from the main the first one grew.

A rename (``git diff -M`` from the merge base) is the same file: it is
measured from the old path's size there.

The CLAUDE.md byte cap (#10596)
-------------------------------
When the cap file carries ``root-guide-bytes <n>``, a ``CLAUDE.md`` over n bytes
that holds more bytes than at the merge base is refused. Every session loads
that file before its first message, so its size is paid on every call. No
path exception clears it: the cap is raised, with
``File-Size-Exception: root-guide-bytes - <reason>``, or the text moves out.
Raising or dropping the line needs that exception, as a raised ``cap`` does;
lowering it needs nothing. An ``@path`` import in that file is refused whatever
the cap: the cap measures the file, while the import loads another file into
every session.

The hub byte cap (#10104)
-------------------------
``hub-bytes <n>`` holds ``CONTRIBUTING.md`` to the rule of a file: over n bytes
and larger than at the merge base is a growth, and the PR body's
``File-Size-Exception: hub-bytes - <reason>`` clears it; the hub's path
exception does not. Measured from the merge base, a declared growth stays green
after a sibling grows the hub too, so no change edits n (#12438): raising it was
the one line two such changes conflicted on. Raising or dropping the line needs
the same exception line. Each chapter that moves out of the hub into
``contributing/`` lowers n to the size it leaves, so the text cannot grow back.

A hub line that is only a pointer is what the hub is for, so an addition of
nothing else passes ``hub-bytes`` while the hub stays under ``hub-ceiling-bytes``.
``hub-section-bytes <n>`` budgets each ``##`` section, and ``default-load-bytes
<n>`` the sum every agent is pointed at, and ``core-bytes <n>`` the ``core`` rules:
``scripts/file_size_budgets.py``.

The file byte cap (#10104)
--------------------------
``file-bytes <n>`` is a second cap on every measured file, in bytes: bytes/4 is
the token proxy, and a file of long prose lines is small to the line cap. A new
file over n, and a file the change pushed across n, are growth as above.
``file-bytes-growth <m>`` is what one change may add to a file already over n.
No line clears a growth past either (#15405); each cap has its own target
for a raise. Why the allowance exists: Docs: file-size-budget.

``audit-grep`` passes the event's base: under ``pull_request`` the first
parent of GitHub's merge commit (``HEAD^1``, the main the merge was built on),
and under ``merge_group`` the ``merge_group`` base SHA, the queue candidate's
parent. ``tests/test_file_size_ratchet.py`` runs the check over the repository
on the ES-free lane with ``--base HEAD``, since that checkout is shallow.

``--list`` prints every measured file over the cap with its size, largest
first, then every file over only the byte cap, and gates nothing.

A generated file is exempt when the root ``.ignore`` hides it AND
``scripts/generated_paths.py`` derives it from a generator's own output list.
Hiding a hand-written file in ``.ignore`` exempts nothing: it is still
measured. The ``.ignore`` match is git's own
(``git ls-files -i --exclude-from=.ignore``), the same gitignore semantics
ripgrep applies to that file. The suffix list and the generated paths live in
that module because the ``.ignore`` coverage test (#10025) reads the same ones.

Untracked files that ``.gitignore`` does not hide are measured too, so a new
file reds before it is committed.

``--defaults-from <core checkout>`` is for a sister's tree (#15855): with no
``scripts/file_size_cap.txt`` the tree is held to core's ``cap`` line alone,
and with no ``.ignore`` it exempts nothing. A sister carries either file only to
override core's default.

Reported, not gated (#10020)
----------------------------
Each run prints the line count of ``CONTRIBUTING.md``, its BYTE size against
its size at the merge base (bytes/4 is the token proxy; the 10-02 ruling on
#10020 freezes the hub while it is cut into topic files), and the total of
the hand-written files under ``contributing/``. A hub that grew is printed as
a finding; no number is checked in for it, the merge base records it. When
the cap file carries ``prose-line-cap <n>``, an ADDED or EDITED markdown prose
line over n characters in :data:`PROSE_SCOPE` is a finding too; a table row,
a fenced code line, a line the change removed elsewhere (a verbatim move) and
an edit of a line that was already over the cap are exempt.

Both PRINT their findings under ``REPORT-ONLY`` and never change the exit
status; #10203 decides when they gate. A report that cannot be computed (git
fails on the docs diff, a file cannot be read) prints one line saying so, and
the run goes on to the verdict on the line cap. Raising the prose cap, or dropping its
line, is judged like a raised ``cap``: it needs
``File-Size-Exception: prose-line-cap - <reason>``. ``--list`` reads no merge
base, and says so instead of printing a base size.

Exit status
-----------
* 0 -- no over-cap file grew and no cap was raised, or each raised cap has
  its exception line.
* 1 -- an over-cap file grew, whatever the body says (#15405); or a cap was
  raised with no well-formed exception line for it; or ``CLAUDE.md`` grew past
  its byte cap; or the tree holds the retired per-file list.
* 4 -- only with ``--no-body-is-advisory`` and no ``--pr-body-file``: a raised
  cap that an exception line could clear, and no body to read one from. The
  pre-push gate reports it as a warning before the pull request exists
  (#10422). A grown file, the retired list and ``CLAUDE.md`` over its byte cap
  are still 1, and a body, when given, is judged as without the flag.
* 3 -- the check could not judge: the cap file or ``.ignore`` is missing or
  malformed, git could not list the tree, the base had no merge base with
  ``HEAD``, the body file did not resolve, or the renderer was unreachable.
  Never reported as clean.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# The rendered-body reader lives with the docs-impact gate; imported, not copied.
_GITHUB_SCRIPTS = REPO_ROOT / ".github" / "scripts"
if str(_GITHUB_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_GITHUB_SCRIPTS))

from check_review_verdict import (  # noqa: E402
    Renderer,
    Unrenderable,
    _run_gh,
    gh_renderer,
    render_when_labelled,
)
from efficiency_ratchet import (  # noqa: E402  (path is set up just above)
    BASELINES_RELATIVE,
    METRICS,
    Unreadable,
    raised_baselines,
)

# Which files are generated, and the measured suffixes: shared with the .ignore
# coverage test, so the two can never disagree (#10021, #10025).
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_body_draft  # noqa: E402  (path is set up just above)
from file_size_budgets import (  # noqa: E402  (path is set up just above)
    CLAUDE_MD,
    CORE_CAP_TARGET,
    DEFAULT_LOAD_CAP_TARGET,
    HUB,
    HUB_SECTION_CAP_TARGET,
    added_lines,
    core_bytes,
    core_refusal,
    default_load,
    default_load_phrase,
    default_load_refusal,
    hub_section_refusals,
    is_pointer_line,
)
from file_size_budgets import FENCE_RE as _FENCE_RE  # noqa: E402  (as above)
from file_size_declared import (  # noqa: E402  (path is set up just above)
    _LABEL_RE,
    _RAW_LABEL_RE,
    WHY_PLACEHOLDER,
    declared_targets,
)
from generated_paths import (  # noqa: E402  (path is set up just above)
    MEASURED_SUFFIXES,
    generated_paths,
    has_suffix,
)
from working_tree_subject import (  # noqa: E402  (path is set up just above)
    ls_files,
    read_bytes_if_present,
    read_if_present,
    working_tree_files,
)

CAP_RELATIVE = "scripts/file_size_cap.txt"
IGNORE_RELATIVE = ".ignore"

#: The per-file list this gate read before #10271. A branch that edited it meets
#: a conflict when it merges main, and keeping the file resolves that conflict
#: while bringing back the list two queued changes collide on, so a tree that
#: holds it is refused.
RETIRED_RELATIVE = "scripts/file_size_ratchet.txt"

#: The exception target that declares a raised cap.
CAP_TARGET = "cap"
#: The exception target that declares a raised or dropped prose-line cap (#10020).
PROSE_CAP_TARGET = "prose-line-cap"
#: The exception target that declares a raised or dropped CLAUDE.md byte cap (#10596).
#: It names the file's role, the repository's root guide, rather than the file:
#: a PR body that names the token must not need a vendor-name justification.
ROOT_GUIDE_CAP_TARGET = "root-guide-bytes"
#: The exception target that declares a raised or dropped hub byte cap (#10104).
HUB_CAP_TARGET = "hub-bytes"
#: The exception targets of the byte budgets of #10104: what each file may hold,
#: what one change may add to a file already over that, what one hub section and
#: the whole hub may hold, and what every agent is pointed at before its task.
FILE_BYTES_CAP_TARGET = "file-bytes"
FILE_BYTES_GROWTH_TARGET = "file-bytes-growth"
HUB_CEILING_TARGET = "hub-ceiling-bytes"
#: The agent definitions together, held to a shrink-only byte cap like
#: CLAUDE.md's (#10361): an agent loads its definition on every call.
AGENT_GUIDES_CAP_TARGET = "agent-guide-bytes"
AGENT_GUIDES_DIR = ".claude/agents"
#: Where an ADDED or EDITED prose line is held to the prose-line cap: the
#: markdown the rulebook and the docs are written in (#10020). A table row is
#: exempt, because grep returns whole lines and a row cannot be wrapped; so is a
#: fenced code line, and a line the same change removed elsewhere (a verbatim move).
PROSE_SCOPE: tuple[str, ...] = (
    "CONTRIBUTING.md",
    "CLAUDE.md",
    ":(glob)contributing/**/*.md",
    ":(glob)docs/**/*.md",
)

#: The same slot and the same value as ``audit_grep_diff.ADVISORY_EXIT_STATUS``:
#: the run judged the tree, and what it found is for the author to act on rather
#: than a refusal. Only ``--no-body-is-advisory`` with no body can produce it.
ADVISORY_EXIT_STATUS = 4

#: Where the gate measures, as git pathspecs: the package sources, the scripts,
#: the front end's source (its tests included: they are read like any source),
#: and the docs and contributor guides. ``tests/`` is outside it for now.
SCOPE: tuple[str, ...] = (
    ":(glob)packages/*/src/**",
    ":(glob)scripts/**",
    ":(glob).github/scripts/**",
    ":(glob)search-ui/src/**",
    ":(glob)docs/**",
    ":(glob)contributing/**",
)

#: Printed every run, never gated: the hub's lines and bytes (#10020), the dir's lines.
REPORTED_FILE = HUB
REPORTED_DIR = "contributing/"

_CAP_RE = re.compile(r"^cap (?P<cap>[1-9]\d*)$")
_PROSE_CAP_RE = re.compile(r"^prose-line-cap (?P<cap>[1-9]\d*)$")
#: One parsing path for every ``<name>-bytes <n>`` line (#10596, #10104, #10361).
_BYTE_CAP_RE = re.compile(r"^(?P<target>[a-z-]+-bytes(?:-growth)?) (?P<cap>[1-9]\d*)$")
#: An ``@path`` import in CLAUDE.md: an ``@`` opening a token, then a non-space.
_IMPORT_RE = re.compile(r"(?:^|(?<=\s))@(?=\S)")
_CODE_SPAN_RE = re.compile(r"(`+).*?\1")
_HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,(?P<count>\d+))? @@")


class CouldNotJudge(Exception):
    """The inputs could not be read; the verdict is UNKNOWN, never clean."""


#: What a report-only computation may raise and still not reach the exit status:
#: this script's own refusal, the file system, a decode or parse, a lookup, git.
REPORT_FAILURES: tuple[type[Exception], ...] = (
    CouldNotJudge,
    OSError,
    ValueError,
    LookupError,
    subprocess.SubprocessError,
)


@dataclass(frozen=True)
class Caps:
    """What the cap file holds: the line cap, and the prose-line cap when set."""

    lines: int
    #: Characters an ADDED or EDITED prose line may hold; ``None``: not reported.
    prose: int | None = None
    #: Bytes :data:`CLAUDE_MD` may hold; ``None``: not capped.
    root_guide: int | None = None
    #: Bytes the agent definitions may hold together (#10361); ``None``: not capped.
    agent_guides: int | None = None
    #: Bytes :data:`REPORTED_FILE`, the hub, may hold; ``None``: not capped (#10104).
    hub: int | None = None
    #: Bytes any measured file may hold; ``None``: not capped (#10104).
    file_bytes: int | None = None
    #: Bytes one change may add to a file over ``file_bytes``; ``None``: none.
    file_bytes_growth: int | None = None
    #: Bytes one ``##`` section of the hub may hold; ``None``: not capped.
    hub_section: int | None = None
    #: Bytes the hub may hold, pointer lines included; ``None``: no ceiling.
    hub_ceiling: int | None = None
    #: Bytes the default load may sum to (:func:`default_load`); ``None``: not capped.
    default_load: int | None = None
    #: Bytes the ``core`` delivery class may hold (:func:`core_bytes`); ``None``: not capped.
    core: int | None = None

    def byte_caps(self) -> dict[str, int | None]:
        """``{target: bytes}`` for each byte-capped file set (see :func:`byte_sums`)."""
        return {
            ROOT_GUIDE_CAP_TARGET: self.root_guide,
            AGENT_GUIDES_CAP_TARGET: self.agent_guides,
        }

    def raisable(self) -> dict[str, int | None]:
        """Each byte cap a change may raise or drop only with its own exception line."""
        return {
            **self.byte_caps(),
            HUB_CAP_TARGET: self.hub,
            FILE_BYTES_CAP_TARGET: self.file_bytes,
            FILE_BYTES_GROWTH_TARGET: self.file_bytes_growth,
            HUB_SECTION_CAP_TARGET: self.hub_section,
            HUB_CEILING_TARGET: self.hub_ceiling,
            DEFAULT_LOAD_CAP_TARGET: self.default_load,
            CORE_CAP_TARGET: self.core,
        }


#: A byte cap's field on :class:`Caps`.
_BYTE_CAP_FIELDS = {
    ROOT_GUIDE_CAP_TARGET: "root_guide",
    AGENT_GUIDES_CAP_TARGET: "agent_guides",
    HUB_CAP_TARGET: "hub",
    FILE_BYTES_CAP_TARGET: "file_bytes",
    FILE_BYTES_GROWTH_TARGET: "file_bytes_growth",
    HUB_SECTION_CAP_TARGET: "hub_section",
    HUB_CEILING_TARGET: "hub_ceiling",
    DEFAULT_LOAD_CAP_TARGET: "default_load",
    CORE_CAP_TARGET: "core",
}


def parse_cap(text: str) -> Caps:
    """The caps from the cap file: comments and blank lines, one ``cap <n>``, and
    at most one each of ``prose-line-cap <n>`` and the byte caps
    (:data:`_BYTE_CAP_FIELDS`); any other line is malformed."""
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    cap: int | None = None
    prose: int | None = None
    byte_caps: dict[str, int] = {}
    for line in lines:
        as_cap = _CAP_RE.match(line)
        if as_cap is not None and cap is None:
            cap = int(as_cap.group("cap"))
            continue
        as_prose = _PROSE_CAP_RE.match(line)
        if as_prose is not None and prose is None:
            prose = int(as_prose.group("cap"))
            continue
        as_bytes = _BYTE_CAP_RE.match(line)
        if (
            as_bytes is not None
            and as_bytes.group("target") in _BYTE_CAP_FIELDS
            and as_bytes.group("target") not in byte_caps
        ):
            byte_caps[as_bytes.group("target")] = int(as_bytes.group("cap"))
            continue
        cap = None
        break
    if cap is None:
        raise CouldNotJudge(
            f"{CAP_RELATIVE} must hold exactly one 'cap <lines>' line, and at most "
            "one 'prose-line-cap <characters>' line and one each of the byte caps "
            f"({', '.join(_BYTE_CAP_FIELDS)}), besides comments"
        )
    return Caps(
        lines=cap,
        prose=prose,
        **{_BYTE_CAP_FIELDS[target]: n for target, n in byte_caps.items()},
    )


# ---------------------------------------------------------------------------
# Measuring the tree
# ---------------------------------------------------------------------------


def _git(root: Path, *args: str) -> str:
    completed = subprocess.run(  # noqa: S603  # argv is the literal "git" "-C", then root (the repository Path main resolved) and args: the ls-files, ls-tree, show and merge-base literals plus SCOPE and a revision merge_base refuses when it opens with a dash
        ["git", "-C", str(root), *args],  # noqa: S607  # the literal "git" is resolved on PATH, as audit-grep runs it; root and args are named on the S603 line above
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise CouldNotJudge(
            f"git {' '.join(args[:2])} failed ({completed.stderr.strip() or completed.returncode})"
        )
    return completed.stdout


def _git_content(root: Path, *args: str) -> str:
    """git's output for a call that returns FILE CONTENT, decoded leniently.

    :func:`_git` decodes strictly and reads a lone CR as a line end. That suits
    the revisions and path names its callers read, and not a diff: a docs line
    may hold any byte, and git ends a line at LF only.
    """
    completed = subprocess.run(  # noqa: S603  # argv is the literal "git" "-C", then root (the repository Path main resolved) and args: the diff literals, the commit merge_base resolved and PROSE_SCOPE
        ["git", "-C", str(root), *args],  # noqa: S607  # the literal "git" is resolved on PATH; root and args are named on the S603 line above
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise CouldNotJudge(f"git {' '.join(args[:3])} failed ({completed.returncode})")
    return completed.stdout.decode("utf-8", errors="replace")


def _listed(root: Path, *args: str, present: bool = False) -> set[str]:
    # The shared enumerator (#8040) takes the options ahead of the pathspec
    # separator, so -c/-o/-i and --exclude-from reach git unchanged.
    try:
        enumerate_paths = working_tree_files if present else ls_files
        paths = enumerate_paths(*args, "--", *SCOPE, root=root)
    except subprocess.CalledProcessError as error:
        raise CouldNotJudge(
            f"listing the tree failed ({error.stderr or error.returncode})"
        ) from error
    return {path for path in paths if has_suffix(path, MEASURED_SUFFIXES)}


def exempt_files(root: Path, *, required: bool = True) -> set[str]:
    """The files in scope that ``.ignore`` hides AND a generator writes.

    With *required* false, a tree with no ``.ignore`` exempts nothing: a
    sister's tree that takes core's defaults (#15855).
    """
    ignore = root / IGNORE_RELATIVE
    if not ignore.is_file():
        if not required:
            return set()
        raise CouldNotJudge(
            f"{IGNORE_RELATIVE} is missing; it is the generated-file list"
        )
    hidden = _listed(root, "-c", "-o", "-i", f"--exclude-from={ignore}")
    return hidden & generated_paths(root)


def renamed_from(root: Path, base: str, head: str | None = None) -> dict[str, str]:
    """``{new path: old path}`` for each file renamed from ``base`` to ``head``.

    ``head`` ``None`` compares with the working tree. Rename detection is git's
    own (``-M``, 50% similarity), so a renamed file that also changed is still
    the same file.

    Only a rename from a path the gate measured counts. The old path's size was
    held to the cap only if it sat in ``SCOPE`` with a measured suffix; a file
    moved in from anywhere else is new, or the move would bring an over-cap file
    in with nothing said. ``SCOPE`` limits the diff, so git pairs no path
    outside it, and the suffix is checked here.
    """
    out = _git(
        root,
        "diff",
        "-M",
        "--name-status",
        "-z",
        "--diff-filter=R",
        "--end-of-options",
        base,
        *([head] if head is not None else []),
        "--",
        *SCOPE,
    )
    fields = out.split("\0")
    renames: dict[str, str] = {}
    at = 0
    while at + 2 < len(fields) and fields[at]:
        if has_suffix(fields[at + 1], MEASURED_SUFFIXES):
            renames[fields[at + 2]] = fields[at + 1]
        at += 3
    return renames


def _merging(root: Path) -> bool:
    """Whether a merge is in progress: ``MERGE_HEAD`` is in the git directory."""
    return (
        root / _git(root, "rev-parse", "--git-path", "MERGE_HEAD").strip()
    ).is_file()


def merge_base(root: Path, base: str) -> str:
    """The commit the change is measured from: the merge base of ``base`` and HEAD.

    In CI that is the event's base itself, because the checked-out commit
    descends from it; locally it is where the branch left ``origin/main``.
    While a merge is in progress ``HEAD`` is still the branch's old tip, so it
    is the base the merge commit will have: that of ``base`` and a merge of
    ``HEAD`` and ``MERGE_HEAD``. A merge of main is then measured from main,
    and a cap main raised or a hub main grew is not the branch's (#12444).
    """
    if base.startswith("-"):
        raise CouldNotJudge(f"{base!r} is not a revision")
    heads = ("HEAD", "MERGE_HEAD") if _merging(root) else ("HEAD",)
    try:
        return _git(root, "merge-base", base, *heads).strip()
    except CouldNotJudge as error:
        raise CouldNotJudge(
            f"{error}; pass --base with a revision HEAD shares history with"
        ) from error


def sizes_at(
    root: Path,
    revision: str,
    paths: set[str],
    count: Callable[[bytes], int] | None = None,
) -> dict[str, int]:
    """``{path: count(blob)}`` at ``revision`` for each of ``paths`` that is a file
    there: lines by default, bytes with ``count=len`` (the hub's reported size, #10020).

    One ``cat-file --batch`` for every path, rather than a ``git show`` each:
    the tree holds over a hundred files past the cap.
    """
    wanted = sorted(paths)
    request = "".join(f"{revision}:{path}\n" for path in wanted).encode()
    completed = subprocess.run(  # noqa: S603  # argv is the literal "git" "-C", then root and the cat-file literals; the revision merge_base resolved and the tree's paths go in on stdin
        ["git", "-C", str(root), "cat-file", "--batch"],  # noqa: S607  # the literal "git" is resolved on PATH; root is named on the S603 line above
        input=request,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise CouldNotJudge(f"git cat-file --batch failed ({completed.returncode})")
    out, at, sizes = completed.stdout, 0, {}
    for path in wanted:
        end = out.index(b"\n", at)
        header = out[at:end].split()
        at = end + 1
        if len(header) == 3 and header[1] in (b"blob", b"tree", b"commit", b"tag"):
            length = int(header[2])
            if header[1] == b"blob":
                sizes[path] = (count or count_lines)(out[at : at + length])
            at += length + 1
    return sizes


def count_lines(data: bytes) -> int:
    """Lines as ``splitlines`` counts them: LF, CRLF and a lone CR each end one.

    A CR-only file is source Python runs, so ``wc -l`` (which sees one line in
    it) is not the measure. ``bytes.splitlines`` honours exactly those three
    endings, not a form feed, and a last line with no ending still counts.
    """
    return len(data.splitlines())


def measure(root: Path, exempt: set[str]) -> dict[str, int]:
    """``{path: lines}`` for every tracked or untracked-unignored file in scope."""
    sizes: dict[str, int] = {}
    listed = _listed(root, "-c", "-o", "--exclude-standard", present=True)
    for path in sorted(listed - exempt):
        data = read_bytes_if_present(path, root=root)
        if data is not None:
            sizes[path] = count_lines(data)
    return sizes


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------


def text_at(root: Path, revision: str, relative: str) -> str | None:
    """The file's text at ``revision``, or ``None`` when it is not there."""
    # `cat-file -e` is a membership test, not an enumeration: no path list comes
    # back to be read. An unknown revision is refused by the rev-parse beside it,
    # so a bad revision cannot pass as "the file did not exist there".
    present = subprocess.run(  # noqa: S603  # argv is the literal "git" "-C", then root and the commit merge_base resolved, plus the cat-file literals and a relative path this module names
        [  # noqa: S607  # the literal "git" is resolved on PATH; root and revision are named on the S603 line above
            "git",
            "-C",
            str(root),
            "cat-file",
            "-e",
            "--end-of-options",
            f"{revision}:{relative}",
        ],
        capture_output=True,
        check=False,
    )
    if present.returncode != 0:
        _git(
            root,
            "rev-parse",
            "--verify",
            "--quiet",
            "--end-of-options",
            f"{revision}^{{commit}}",
        )
        return None
    return _git(root, "show", "--end-of-options", f"{revision}:{relative}")


def cap_at(root: Path, revision: str) -> Caps | None:
    """The caps at ``revision``, or ``None`` when the cap file is not there."""
    text = text_at(root, revision, CAP_RELATIVE)
    return None if text is None else parse_cap(text)


def check_tree(
    sizes: dict[str, int],
    before: dict[str, int],
    cap: int,
    renamed: dict[str, str] | None = None,
) -> dict[str, str]:
    """``{path: what it did}`` for each over-cap file the change grew.

    ``sizes`` is the tree now; ``before`` holds sizes at the merge base, keyed
    by the path there, and ``renamed`` maps a path now to its path there. A
    file absent from ``before`` is new. A file over the cap that is no larger
    than it was is what main already held, and a red for it would be a red for
    every change behind the one that grew it.
    """
    origin = renamed or {}
    grew: dict[str, str] = {}
    for path, lines in sorted(sizes.items()):
        if lines <= cap:
            continue
        old = origin.get(path, path)
        was = before.get(old)
        if was is None:
            grew[path] = f"new at {lines} lines, over the cap of {cap}"
        elif lines > was:
            source = f" (renamed from {old})" if old != path else ""
            grew[path] = (
                f"grew from {was} to {lines} lines{source}, over the cap of {cap}"
            )
    return grew


def check_tree_bytes(
    sizes: dict[str, int],
    before: dict[str, int],
    cap: int,
    allowance: int,
    renamed: dict[str, str] | None = None,
) -> dict[str, str]:
    """``{path: what it did}`` for each file refused by its byte size (#10104).

    As :func:`check_tree`, in bytes, but a file already over the cap may gain
    *allowance* in one change. Its path's exception line clears it.
    """
    origin = renamed or {}
    grew: dict[str, str] = {}
    for path, size in sorted(sizes.items()):
        if size <= cap:
            continue
        old = origin.get(path, path)
        was = before.get(old)
        if was is None:
            grew[path] = f"new at {size} bytes, over the byte cap of {cap}"
        elif was <= cap:
            grew[path] = f"grew from {was} to {size} bytes, over the byte cap of {cap}"
        elif size - was > allowance:
            grew[path] = (
                f"grew by {size - was} bytes, from {was} to {size}, more than the"
                f" {allowance} one change may add to a file over the byte cap of {cap}"
            )
    return grew


def byte_cap_refusal(
    target: str, cap: int | None, now: int | None, before: int | None
) -> str | None:
    """Why a byte-capped file set is refused, or ``None`` (#10596, #10361).

    It is refused when it is over its byte cap and holds more bytes than at the
    merge base (absent there counts as zero), as a file over the line cap is.
    A path exception does not clear it: the cap is raised, with its own
    exception line, or the text is cut.
    """
    if cap is None or now is None or now <= cap or now <= (before or 0):
        return None
    what, why = _BYTE_CAPPED[target]
    return (
        f"{what}: {now} bytes, over the {target} cap of {cap}"
        f" (it was {before if before is not None else 'absent'} at the merge base)."
        f" {why}, so move the text to the topic file it belongs in"
        " and leave a pointer, or raise the cap with 'File-Size-Exception:"
        f" {target} - <reason>' (contributing/file-size-budget.md)."
    )


#: Each byte cap: what it measures, and why its size is paid on every call.
_BYTE_CAPPED = {
    ROOT_GUIDE_CAP_TARGET: (CLAUDE_MD, "Every session loads it"),
    AGENT_GUIDES_CAP_TARGET: (
        f"{AGENT_GUIDES_DIR}/*.md together",
        "Each dispatched agent loads its definition",
    ),
}


def byte_capped_paths(root: Path, revision: str | None) -> set[str]:
    """The files one byte cap sums, for every target: in the tree, or at ``revision``.

    The agent definitions are the ``*.md`` files directly in
    :data:`AGENT_GUIDES_DIR`; the tree side lists the disk, as the line cap
    measures untracked files too, and the revision side asks git.
    """
    if revision is None:
        agents = {
            f"{AGENT_GUIDES_DIR}/{path.name}"
            for path in (root / AGENT_GUIDES_DIR).glob("*.md")
            if path.is_file()
        }
    else:
        listed = _git(
            root,
            "ls-tree",
            "--name-only",
            "-z",
            "--end-of-options",
            revision,
            f"{AGENT_GUIDES_DIR}/",
        )
        agents = {p for p in listed.split("\0") if p.endswith(".md")}
    return {CLAUDE_MD} | agents


def _byte_target(path: str) -> str:
    return ROOT_GUIDE_CAP_TARGET if path == CLAUDE_MD else AGENT_GUIDES_CAP_TARGET


def byte_sums(sizes: dict[str, int]) -> dict[str, int | None]:
    """``{target: bytes}`` from per-path sizes; ``None`` when no file of it exists."""
    sums: dict[str, int | None] = dict.fromkeys(_BYTE_CAPPED)
    for path, size in sizes.items():
        target = _byte_target(path)
        sums[target] = (sums[target] or 0) + size
    return sums


def hub_refusal(caps: Caps, now: int | None, before: int | None) -> str | None:
    """Why the hub is refused past its ceiling, or ``None`` (#10104).

    Over ``hub-ceiling-bytes`` and holding more bytes than at the merge base.
    No exception line clears it, pointer lines included: the text moves to a
    ``contributing/`` topic file, or the ceiling is raised with its own line.
    """
    ceiling = caps.hub_ceiling
    if now is None or now <= (before or 0) or ceiling is None or now <= ceiling:
        return None
    return (
        f"{REPORTED_FILE}: {now} bytes, over the {HUB_CEILING_TARGET} cap of {ceiling}"
        f" (it was {before if before is not None else 'absent'} at the merge base)."
        " The hub is the table of contents (#10104): put the new text in the"
        " contributing/ topic file it belongs in and leave a pointer, or raise the"
        f" cap with 'File-Size-Exception: {HUB_CEILING_TARGET} - <reason>'"
        " (contributing/file-size-budget.md)."
    )


def hub_growth(
    caps: Caps, now: int | None, before: int | None, pointer_only: bool = False
) -> str | None:
    """How the hub grew past ``hub-bytes``, or ``None`` (#10104, #12438).

    Over its byte cap and holding more bytes than at the merge base. As a
    file's growth, it is cleared by the PR body's ``File-Size-Exception:
    hub-bytes - <reason>`` line and not by the hub's path exception. It is
    measured from the merge base, so no change edits the number: two changes
    that each grow the hub merge in either order with no edit (#12438).
    An addition of only pointer lines (*pointer_only*) does not count, and the
    ceiling is what bounds it, so with no ceiling it counts.
    """
    if now is None or now <= (before or 0) or caps.hub is None or now <= caps.hub:
        return None
    if pointer_only and caps.hub_ceiling is not None:
        return None
    return (
        f"{REPORTED_FILE}: {now} bytes, over the {HUB_CAP_TARGET} cap of {caps.hub}"
        f" (it was {before if before is not None else 'absent'} at the merge base)"
    )


def hub_refusals(
    root: Path, caps: Caps, base_commit: str, now: int | None, was: int | None
) -> tuple[list[str], str | None]:
    """The hub's refusals (its ceiling, its sections) and its growth past ``hub-bytes``.

    The refusals no exception line clears; the growth is declared (:func:`hub_growth`).
    A hub refused past its ceiling has no growth to declare: no line clears it.
    """
    if now is None or (caps.hub_section is None and caps.hub_ceiling is None):
        return [], hub_growth(caps, now, was)
    try:
        text = read_if_present(root / REPORTED_FILE) or ""
    except (OSError, ValueError) as error:
        raise CouldNotJudge(str(error)) from error
    before = text_at(root, base_commit, REPORTED_FILE) or ""
    sections = hub_section_refusals(caps.hub_section, before, text)
    refusal = hub_refusal(caps, now, was)
    if refusal is not None:
        return [refusal, *sections], None
    pointers = all(map(is_pointer_line, added_lines(before, text)))
    return sections, hub_growth(caps, now, was, pointers)


def _default_load(root: Path) -> dict[str, int]:
    try:
        return default_load(root)
    except (OSError, ValueError, LookupError) as error:
        raise CouldNotJudge(f"the default load could not be read: {error}") from error


def _core_bytes(root: Path) -> int:
    try:
        return core_bytes(root)
    except (OSError, ValueError, LookupError) as error:
        raise CouldNotJudge(f"the core rules could not be read: {error}") from error


def root_guide_import_refusal(text: str) -> str | None:
    """Why :data:`CLAUDE_MD` is refused for an ``@path`` import, or ``None`` (#10596).

    The harness expands an ``@path`` token in this file into every session's
    context, so a file that shrank under the byte cap could still load any
    amount: the cap measures the file, not what it loads. No exception clears
    it; the file links its detail instead.

    An import is an ``@`` that opens a whitespace-separated token, anywhere on
    the line, outside a code span or a fenced block, where the harness does not
    expand one; so an address like ``a@b.c`` and a lone ``@`` pass.
    """
    found: list[int] = []
    fenced = False
    for number, line in enumerate(text.splitlines(), start=1):
        if _FENCE_RE.match(line):
            fenced = not fenced
            continue
        if not fenced and _IMPORT_RE.search(_CODE_SPAN_RE.sub("", line)):
            found.append(number)
    if not found:
        return None
    where = ", ".join(str(number) for number in found)
    one = len(found) == 1
    return (
        f"{CLAUDE_MD}: {'line' if one else 'lines'} {where} "
        f"{'holds' if one else 'hold'} an '@path' import, which loads the named"
        " file into every session past the"
        f" {ROOT_GUIDE_CAP_TARGET} cap. Link the file instead ([name](path));"
        " no exception clears this (contributing/file-size-budget.md)."
    )


def hub_bytes(root: Path) -> int | None:
    """The hub's size in bytes now, or ``None`` when it is not in the tree."""
    data = read_bytes_if_present(root / REPORTED_FILE)
    return None if data is None else len(data)


def hub_bytes_at(root: Path, base_commit: str) -> tuple[int | None, bool]:
    """The hub's bytes at the merge base, and whether that read worked.

    The size feeds the report only, so a read that fails is reported as a base
    that was not read and never becomes the run's exit status.
    """
    try:
        sizes = sizes_at(root, base_commit, {REPORTED_FILE}, count=len)
    except REPORT_FAILURES:
        return None, False
    return sizes.get(REPORTED_FILE), True


def hub_phrase(now: int | None, before: int | None, *, base_read: bool) -> str:
    """The hub's bytes against the merge base, for the report line (#10020).

    ``before`` is its size at the merge base, ``None`` when it was not there.
    When no base was read (``--list``), the phrase says so rather than naming
    a size the run did not measure.
    """
    if now is None:
        return "no bytes (it is not in the tree)"
    phrase = f"{now} bytes (about {now // 4} tokens; "
    if not base_read:
        return phrase + "the merge base was not read)"
    if before is None:
        return phrase + "none at the merge base)"
    return phrase + f"was {before} at the merge base)"


def report(root: Path, sizes: dict[str, int], cap: int, hub: str) -> str:
    rulebook_bytes = read_bytes_if_present(root / REPORTED_FILE)
    rulebook_lines = count_lines(rulebook_bytes) if rulebook_bytes is not None else 0
    guides = sum(n for path, n in sizes.items() if path.startswith(REPORTED_DIR))
    over = sum(1 for lines in sizes.values() if lines > cap)
    return (
        f"file-size: measured {len(sizes)} files against a cap of {cap} lines; "
        f"{over} over it. Reported, not gated: {REPORTED_FILE} "
        f"{rulebook_lines} lines and {hub}, hand-written {REPORTED_DIR} {guides} lines."
    )


def measure_bytes(root: Path, paths: set[str]) -> dict[str, int]:
    """``{path: bytes}`` for each of ``paths`` still in the tree."""
    return {
        path: len(data)
        for path in paths
        if (data := read_bytes_if_present(path, root=root)) is not None
    }


# ---------------------------------------------------------------------------
# Reported, not gated: the hub's bytes and the prose-line cap (#10020, R-C14)
# ---------------------------------------------------------------------------


def lf_lines(text: str) -> list[str]:
    """The lines of ``text`` as git numbers them: ended by LF, and by nothing else.

    ``str.splitlines`` also ends a line at U+2028, a form feed and a lone CR, so
    its line numbers drift from the diff's in a file that holds one. The CR of a
    CRLF ending is dropped: it is not part of the line a reader sees.
    """
    return [line.removesuffix("\r") for line in text.split("\n")]


def prose_mask(text: str) -> list[bool]:
    """For each line of a markdown text: is it PROSE (not a table row, not fenced code)?"""
    mask: list[bool] = []
    fenced = False
    for line in lf_lines(text):
        if _FENCE_RE.match(line):
            fenced = not fenced
            mask.append(False)
            continue
        mask.append(not fenced and not line.lstrip().startswith("|"))
    return mask


def long_added_lines(
    added: dict[str, list[int]],
    removed: set[str],
    texts: dict[str, str],
    cap: int,
    preimage: dict[str, dict[int, str]] | None = None,
) -> list[str]:
    """Each ADDED or EDITED prose line over ``cap`` characters, as a finding.

    ``added`` maps a path to its added line numbers (1-based, in ``texts``);
    ``removed`` holds every line the same change removed, so a verbatim move of
    an existing long line is not an addition. ``preimage`` maps an added line to
    the removed line it replaces, paired by position within its hunk; an edit of
    a line that was ALREADY over the cap is exempt, so a one-word fix in one of
    the existing long lines does not force a rewrap (touched-only).
    """
    problems: list[str] = []
    before = preimage or {}
    for path in sorted(added):
        lines = lf_lines(texts.get(path, ""))
        mask = prose_mask(texts.get(path, ""))
        for number in added[path]:
            if number > len(lines) or not mask[number - 1]:
                continue
            text = lines[number - 1]
            was = before.get(path, {}).get(number)
            if len(text) > cap and text not in removed and not (was and len(was) > cap):
                problems.append(
                    f"{path}:{number}: an added or edited prose line of {len(text)} "
                    f"characters, over the {PROSE_CAP_TARGET} of {cap}. Break it into "
                    "sentences or list items; a table row is exempt."
                )
    return problems


def added_prose(
    root: Path, base_commit: str, exempt: set[str]
) -> tuple[dict[str, list[int]], set[str], dict[str, str], dict[str, dict[int, str]]]:
    """What the change added to and removed from :data:`PROSE_SCOPE`, from the merge
    base, and each added line's pre-image: the removed line at the same position
    in the same hunk.

    A path git still quotes with ``core.quotePath`` off (one holding a quote, a
    backslash or a control character) is not read.
    """
    diff = _git_content(
        root,
        "-c",
        "core.quotePath=false",
        "diff",
        "-U0",
        "--no-color",
        "--no-ext-diff",
        "--no-renames",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        "--end-of-options",
        base_commit,
        "--",
        *PROSE_SCOPE,
    )
    added: dict[str, list[int]] = {}
    removed: set[str] = set()
    preimage: dict[str, dict[int, str]] = {}
    path: str | None = None
    hunk_removed: list[str] = []
    start, count = 0, 0
    # A file's "---" and "+++" lines are read only ahead of its first hunk: past
    # it, an added line that opens with "++ " reads "+++ " too.
    in_header = False
    for raw in diff.split("\n"):
        if raw.startswith("diff --git "):
            path, in_header, count = None, True, 0
        elif raw.startswith("@@"):
            in_header = False
            hunk = _HUNK_RE.match(raw)
            if hunk is not None and path is not None:
                start, count = int(hunk.group("start")), int(hunk.group("count") or 1)
                added.setdefault(path, []).extend(range(start, start + count))
                hunk_removed = []
        elif in_header:
            if raw.startswith("+++ b/"):
                # git ends the name with a tab when it holds a space.
                path = raw[6:].removesuffix("\t")
        elif raw.startswith("-"):
            line = raw[1:].removesuffix("\r")
            removed.add(line)
            if path is not None:
                hunk_removed.append(line)
                # -U0: the n-th removed line of a hunk pairs with its n-th added
                # line; a removed line past the hunk's added count pairs with none.
                if len(hunk_removed) <= count:
                    preimage.setdefault(path, {})[start + len(hunk_removed) - 1] = line
    untracked = {
        name
        for name in _git(
            root, "ls-files", "-z", "-o", "--exclude-standard", "--", *PROSE_SCOPE
        ).split("\0")
        if name
    }
    texts: dict[str, str] = {}
    for name in sorted(set(added) | untracked):
        data = read_bytes_if_present(name, root=root)
        if name in exempt or data is None:
            added.pop(name, None)
            continue
        texts[name] = data.decode("utf-8", errors="replace")
        if name in untracked:
            added[name] = list(range(1, len(lf_lines(texts[name])) + 1))
    return added, removed, texts, preimage


def reported_findings(
    root: Path,
    base_commit: str,
    caps: Caps,
    exempt: set[str],
    hub_now: int | None,
    hub_before: int | None,
) -> tuple[list[str], str | None]:
    """The REPORT-ONLY findings: the hub grew in bytes, and each long prose line.

    The second value is why the prose lines could not be read, ``None`` when
    they were. It is returned, not raised: nothing here reaches the exit status.
    """
    findings: list[str] = []
    failure: str | None = None
    if hub_now is not None and hub_before is not None and hub_now > hub_before:
        findings.append(
            f"{REPORTED_FILE}: grew from {hub_before} to {hub_now} bytes; the #10020 "
            "ruling freezes the hub while it is cut into topic files."
        )
    if caps.prose is not None:
        try:
            added, removed, texts, preimage = added_prose(root, base_commit, exempt)
            findings += long_added_lines(added, removed, texts, caps.prose, preimage)
        except REPORT_FAILURES as error:
            failure = f"{type(error).__name__}: {' '.join(str(error).split())}"
    return findings, failure


def _declared(body_file: str | None, render: Renderer | None) -> set[str] | None:
    """The body's exception targets; ``None`` when no body was given."""
    if body_file is None:
        return None
    body = Path(body_file)
    if not body.is_file():
        raise CouldNotJudge(f"the body file {body} does not exist")
    renderer = render if render is not None else gh_renderer(_run_gh)
    try:
        html = render_when_labelled(
            renderer,
            body.read_text(encoding="utf-8", errors="replace"),
            _RAW_LABEL_RE,
        )
    except Unrenderable as error:
        raise CouldNotJudge(
            f"the body could not be rendered ({error}): a body is rendered through gh, "
            "so check that gh is reachable and authenticated (gh auth status) and "
            "run this again"
        ) from error
    except FileNotFoundError as error:
        if error.filename != "gh":
            raise
        raise CouldNotJudge(
            "the body could not be rendered: gh is not installed, and the body "
            "is rendered through it"
        ) from error
    return declared_targets(html)


def rendered_from(html: Path) -> Renderer:
    """The body as the caller already rendered it, for a run with no ``gh`` token.

    The VM's mechanical checks render the body with their own ``gh`` and run this
    script under a scrubbed environment (#12372).
    """

    def render(_body: str) -> str:
        if not html.is_file():
            raise Unrenderable(f"the rendered body {html} does not exist")
        return html.read_text(encoding="utf-8", errors="replace")

    return render


def default_caps(core: Path) -> Caps:
    """Core's line cap alone: what a sister tree with no cap file is held to (#15855).

    Core's byte caps measure core's own files (``CLAUDE.md``, the hub, the agent
    guides), so a sister takes none of them.
    """
    cap_file = core / CAP_RELATIVE
    if not cap_file.is_file():
        raise CouldNotJudge(
            f"--defaults-from {core} holds no {CAP_RELATIVE}, so there is no core "
            "cap to hold the tree to; point it at an elastic/prism checkout, or add "
            f"a {CAP_RELATIVE} of the tree's own"
        )
    return Caps(lines=parse_cap(cap_file.read_text(encoding="utf-8")).lines)


def _measured(
    root: Path, defaults: Path | None = None
) -> tuple[Caps, set[str], dict[str, int]]:
    cap_file = root / CAP_RELATIVE
    if cap_file.is_file():
        caps = parse_cap(cap_file.read_text(encoding="utf-8"))
    elif defaults is not None:
        caps = default_caps(defaults)
    else:
        raise CouldNotJudge(f"{CAP_RELATIVE} is missing")
    exempt = exempt_files(root, required=defaults is None)
    return caps, exempt, measure(root, exempt)


def list_main(root: Path, defaults: Path | None = None) -> int:
    caps, _exempt, sizes = _measured(root, defaults)
    cap = caps.lines
    print(report(root, sizes, cap, hub_phrase(hub_bytes(root), None, base_read=False)))
    if caps.default_load is not None:
        print(default_load_phrase(caps.default_load, _default_load(root)))
    for path, lines in sorted(sizes.items(), key=lambda item: (-item[1], item[0])):
        if lines > cap:
            print(f"{lines:>6} {path}")
    if caps.file_bytes is not None:
        under = {path for path, lines in sizes.items() if lines <= cap}
        by_size = measure_bytes(root, under).items()
        for path, size in sorted(by_size, key=lambda item: (-item[1], item[0])):
            if size > caps.file_bytes:
                print(f"{size:>6} bytes {path}")
    return 0


#: The last line of every growth refusal: the cap exists to cut the context a task
#: reads, so a split that leaves every part to be read in turn gains nothing (#10021).
SPLIT_HINT = (
    "split it into chapters, not pages: an overview plus self-contained parts "
    "(contributing/file-size-budget.md#how-to-split-chapters-not-pages)"
)


#: What a line ``scripts/file_size_lines.py`` wrote for a grown file said in place
#: of a reason (#13716). No line clears a file's growth since #15405, and the
#: writer drops a line that carries this from a body.
WRITTEN_REASON = "written from the diff by scripts/file_size_lines.py"
#: Why a grown file's refusal names no line to add (#15405).
NO_WAIVER = (
    "No line clears a file's growth (#15405): move at least as much out of it, "
    "into a new module, as the change adds"
)


def policy_target(target: str) -> bool:
    """A cap or a baseline, raised or dropped: a choice whose reason only its author knows."""
    return target in {CAP_TARGET, PROSE_CAP_TARGET, *_BYTE_CAP_FIELDS, *METRICS}


def exception_line(target: str, what: str) -> str:
    """The ``File-Size-Exception`` line a raised cap needs, accepted pasted as is (#10966).

    It asks for the why in plain words. No angle brackets: the body is read as
    GitHub renders it, where ``<reason>`` is an HTML tag and renders to nothing.
    A grown file has no line (#15405): :func:`remedy`.
    """
    return f"File-Size-Exception: `{target}` - {what}; the split waits because {WHY_PLACEHOLDER}"


def remedy(target: str, what: str) -> str:
    """What clears one growth: a cap's exception line, or a file's move (#15405)."""
    if policy_target(target):
        return exception_line(target, what)
    return f"`{target}`: {what}. {NO_WAIVER}."


def print_unread_lines(body_file: str, targets: set[str]) -> None:
    """Name each body line labelled for a *target* that the gate did not read.

    *targets* are the growths the body does not declare. A line that names one
    of them is there, so the agent pasted it and the gate read no reason or no
    target from it: say so, or the next refusal reads the same as the last.
    """
    try:
        text = Path(body_file).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    for raw in text.splitlines():
        label = _LABEL_RE.match(raw)
        if not label:
            continue
        for target in sorted(targets):
            if target in label.group("rest") and WHY_PLACEHOLDER in raw:
                print(
                    f"file-size: {body_file} has a line for `{target}` whose reason is "
                    f"still the placeholder: replace {WHY_PLACEHOLDER} with the real "
                    f"reason: {raw.strip()}"
                )
            elif target in label.group("rest"):
                print(
                    f"file-size: {body_file} has a line for `{target}` that the gate "
                    f"does not read: {raw.strip()}. The body is read as GitHub renders "
                    "it: a word in angle brackets such as <reason> is an HTML tag and "
                    "renders to nothing, and the path is plain text or one code span. "
                    "Replace that line with the one printed for it."
                )


def check_main(
    root: Path,
    base: str,
    body_file: str | None,
    render: Renderer | None,
    no_body_is_advisory: bool = False,
    defaults: Path | None = None,
) -> int:
    if (root / RETIRED_RELATIVE).is_symlink() or (root / RETIRED_RELATIVE).exists():
        print(
            f"file-size: {RETIRED_RELATIVE} is retired and this tree holds it "
            f"(#10271). Run `git rm {RETIRED_RELATIVE}`: if merging main stopped "
            "on it, that is the resolution. A file your change grew past the cap "
            "moves as much out of it as the change adds, into a new module "
            "(#15405), instead of a line in that list."
        )
        return 1
    caps, exempt, sizes, base_commit, grew = _growth(root, base, defaults)
    cap = caps.lines
    core_now = read_bytes_if_present(root / CLAUDE_MD)
    core_refusals: list[str] = []
    capped = {t: n for t, n in caps.byte_caps().items() if n is not None}
    if capped:
        now_sizes = {
            path: len(data)
            for path in byte_capped_paths(root, None)
            if (data := read_bytes_if_present(root / path)) is not None
        }
        before_sizes = sizes_at(
            root, base_commit, byte_capped_paths(root, base_commit), count=len
        )
        now_sums, before_sums = byte_sums(now_sizes), byte_sums(before_sizes)
        for target, limit in capped.items():
            size_refusal = byte_cap_refusal(
                target, limit, now_sums[target], before_sums[target]
            )
            if size_refusal is not None:
                core_refusals.append(size_refusal)
    # Not tied to the byte cap: dropping the cap line must not admit an import.
    if core_now is not None:
        import_refusal = root_guide_import_refusal(
            core_now.decode("utf-8", errors="replace")
        )
        if import_refusal is not None:
            core_refusals.append(import_refusal)
    now = hub_bytes(root)
    was, base_read = hub_bytes_at(root, base_commit)
    if caps.hub is not None and not base_read and now is not None and now > caps.hub:
        raise CouldNotJudge(
            f"{REPORTED_FILE} is over the {HUB_CAP_TARGET} cap and its size at the"
            " merge base could not be read, so whether it grew is unknown"
        )
    hub_hard, hub_grew = hub_refusals(root, caps, base_commit, now, was)
    core_refusals += hub_hard
    if hub_grew is not None:
        # A raised cap and a growth past it are declared by the same line.
        grew[HUB_CAP_TARGET] = "; ".join(
            filter(None, (grew.get(HUB_CAP_TARGET), hub_grew))
        )
    print(report(root, sizes, cap, hub_phrase(now, was, base_read=base_read)))
    if caps.default_load is not None:
        parts = _default_load(root)
        print(default_load_phrase(caps.default_load, parts))
        load_refusal = default_load_refusal(caps.default_load, parts)
        if load_refusal is not None:
            core_refusals.append(load_refusal)
    if caps.core is not None:
        size = _core_bytes(root)
        print(f"file-size: the core rules are {size} of {caps.core} bytes.")
        refused = core_refusal(caps.core, size)
        if refused is not None:
            core_refusals.append(refused)
    print(f"file-size: the change is measured from {base_commit[:12]} ({base}).")
    # REPORT-ONLY: printed, never in the exit status; #10203 decides when these gate.
    reported, failure = reported_findings(root, base_commit, caps, exempt, now, was)
    if failure is not None:
        print(
            "file-size: REPORT-ONLY, not gated: the prose-line report could not be "
            f"computed ({failure}). The verdict on the line cap is unaffected."
        )
    if reported:
        print(
            f"file-size: REPORT-ONLY, not gated (#10203 decides when): {len(reported)} "
            "byte or prose-line finding(s)."
        )
        for finding in reported:
            print(f"  {finding}")
    # No exception line clears this one, so it is 1 with or without a body.
    for refusal in core_refusals:
        print(f"file-size: {refusal}")
    hard = 1 if core_refusals else 0
    # A grown file is refused whatever the body says (#15405): no render for it.
    files = {t: what for t, what in grew.items() if not policy_target(t)}
    grew = {t: what for t, what in grew.items() if policy_target(t)}
    if files:
        print(f"file-size: {len(files)} over-cap file(s) grew. {NO_WAIVER}:")
        for target, what in sorted(files.items()):
            print(f"  {target}: {what}.")
        print(SPLIT_HINT)
        hard = 1
    if not grew:
        return hard
    declared = _declared(body_file, render)
    missing = {
        target: what
        for target, what in grew.items()
        if declared is None or target not in declared
    }
    for target in sorted(set(grew) - set(missing)):
        print(f"  {target}: {grew[target]}; explained by its File-Size-Exception line.")
    for target, what in missing.items():
        print(f"  {target}: {what}.")
    if not missing:
        return hard
    where = (
        "the PR body"
        if declared is not None
        else "the PR body (none was given: pass --pr-body-file)"
    )
    if body_file is not None:
        print_unread_lines(body_file, set(missing))
    print(
        f"file-size: {len(missing)} undeclared cap change(s). Add to {where}, "
        "for each one, this line, and finish its reason:"
    )
    for target, what in sorted(missing.items()):
        print(f"  {exception_line(target, what)}")
    # Every entry of ``missing`` is one an exception line clears, and with no
    # body none could have been read; the retired list returned above, and a
    # grown file or the CLAUDE.md refusal, which no line clears, keep it at 1.
    advisory = no_body_is_advisory and declared is None and not hard
    return ADVISORY_EXIT_STATUS if advisory else 1


def _growth(
    root: Path, base: str, defaults: Path | None = None
) -> tuple[Caps, set[str], dict[str, int], str, dict[str, str]]:
    """The measured tree, the merge base, and what grew from it: target -> how."""
    caps, exempt, sizes = _measured(root, defaults)
    cap = caps.lines
    base_commit = merge_base(root, base)
    over = {path for path, lines in sizes.items() if lines > cap}
    renamed = renamed_from(root, base_commit)
    before = sizes_at(root, base_commit, {renamed.get(path, path) for path in over})
    grew = check_tree(sizes, before, cap, renamed)
    if caps.file_bytes is not None:
        bytes_now = measure_bytes(root, set(sizes))
        heavy = {path for path, size in bytes_now.items() if size > caps.file_bytes}
        bytes_before = sizes_at(
            root, base_commit, {renamed.get(path, path) for path in heavy}, count=len
        )
        allowance = caps.file_bytes_growth or 0
        for path, what in check_tree_bytes(
            bytes_now, bytes_before, caps.file_bytes, allowance, renamed
        ).items():
            grew.setdefault(path, what)
    # A change that first checks the cap file in raises nothing: no cap preceded it.
    caps_before = cap_at(root, base_commit)
    if caps_before is not None and cap > caps_before.lines:
        grew[CAP_TARGET] = f"raised from {caps_before.lines} to {cap} lines"
    # No prose cap is no limit, so adding one tightens and dropping one loosens.
    if caps_before is not None and caps_before.prose is not None:
        if caps.prose is None:
            grew[PROSE_CAP_TARGET] = f"dropped; it was {caps_before.prose} characters"
        elif caps.prose > caps_before.prose:
            grew[PROSE_CAP_TARGET] = (
                f"raised from {caps_before.prose} to {caps.prose} characters"
            )
    # The same for each byte cap (#10596, #10104, #10361): no line is no limit.
    if caps_before is not None:
        now_caps = caps.raisable()
        for target, was in caps_before.raisable().items():
            if was is None:
                continue
            if now_caps[target] is None:
                grew[target] = f"dropped; it was {was} bytes"
            elif (now_caps[target] or 0) > was:
                grew[target] = f"raised from {was} to {now_caps[target]} bytes"
    # A raised efficiency baseline (#10361) is declared the same way, by metric.
    try:
        grew.update(
            raised_baselines(
                text_at(root, base_commit, BASELINES_RELATIVE),
                read_if_present(root / BASELINES_RELATIVE),
            )
        )
    except Unreadable as error:
        raise CouldNotJudge(str(error)) from error
    return caps, exempt, sizes, base_commit, grew


#: The variable the push gate reads the PR body from; at commit time too (#10892).
BODY_ENV = "PRISM_PR_BODY_FILE"


def commit_body_file(
    given: str | None, environ: Mapping[str, str], root: Path
) -> str | None:
    """The PR body the commit-time step reads (#11464).

    ``--pr-body-file``, else ``PRISM_PR_BODY_FILE``, else the draft in *root*,
    the tree being measured, that ``scripts/pr_open.py`` posts
    (:mod:`pr_body_draft`, its older place included), when that file exists.
    A commit runs with no way to name a body (the hook's arguments are fixed),
    so the draft that justifies a growth is read at commit time as the push
    gate reads it, rather than refused there.
    """
    if given or environ.get(BODY_ENV):
        return given or environ.get(BODY_ENV)
    draft = pr_body_draft.draft_body_file(root)
    return str(draft) if draft.is_file() else None


def _carried(root: Path, base_commit: str) -> set[str]:
    """The targets this commit or its branch carries: staged, or changed since the base.

    The tree is measured with untracked files in it, and pre-commit does not
    stash those. An untracked over-cap file is not part of the commit, so it
    may only warn (#10892 review). The cap targets ride on the cap file.
    """
    paths = set(_git(root, "diff", "--cached", "--name-only", "-z").split("\0"))
    paths |= set(
        _git(
            root, "diff", "--name-only", "-z", "--end-of-options", base_commit, "HEAD"
        ).split("\0")
    )
    paths.discard("")
    if CAP_RELATIVE in paths:
        paths |= {CAP_TARGET, PROSE_CAP_TARGET, *_BYTE_CAP_FIELDS}
    if BASELINES_RELATIVE in paths:
        paths |= set(METRICS)
    return paths


def warn_at_commit(
    root: Path,
    base: str,
    body_file: str | None = None,
    *,
    agent: bool = False,
    render: Renderer | None = None,
) -> int:
    """The commit-time hook (#10559, #10892): name what clears each growth.

    A grown file is never declared (#15405): its line is the move it needs,
    and a body changes nothing for it. A raised cap needs its exception line.

    With nothing grown it prints nothing and reads no body (pre-commit's own
    hook-id and duration lines still show under ``verbose``). When something
    grew, the same growth the push gate judges:

    * *body_file* given (:func:`commit_body_file`): the body is judged as the
      push gate judges it. A growth it does not declare refuses the commit
      (exit 1). The push gate would refuse the same body after its full run,
      about 10 minutes (#10892).
    * no body, *agent* (``AGENT_TMP`` is set, as in every agent commit): exit 1.
      An agent commits an over-cap growth with the body that declares it.
      A body file named but not written yet is no body here (#11472).
    * no body, not an agent: a warning and exit 0, because the PR body may not
      exist yet.

    A check that could not judge, a body that could not be rendered included,
    is left to the push hook: one line, and the warning in place of a refusal.
    Even an error this module did not foresee never fails a commit. The whole
    tree is measured from the merge base, so a branch that already grew a file
    is judged again on every later commit. Only a growth the commit carries
    (staged, or changed on the branch since the base) is refused; an untracked
    file pre-commit did not stash only warns. A merge in progress is measured
    from the base its commit will have (:func:`merge_base`), as the push gate
    measures it once it is committed.
    """
    try:
        _caps, _exempt, _sizes, base_commit, grew = _growth(root, base)
    except Exception as error:  # noqa: BLE001 - a check that could not judge must never fail a commit
        print(
            f"file-size warning skipped: {type(error).__name__}: {error}".splitlines()[
                0
            ]
        )
        return 0
    if not grew:
        return 0
    missing = grew
    refuse = agent
    absent = None
    if agent and body_file and not Path(body_file).is_file():
        # A brief names the body file on every commit, before an impl agent
        # drafts it: a file not written yet is no body (#11472).
        absent, body_file = body_file, None
    if body_file:
        # A body is rendered only for a cap: no line clears a file (#15405); a
        # missing one is still read, so it is named as one.
        read = any(map(policy_target, grew)) or not Path(body_file).is_file()
        try:
            declared = (_declared(body_file, render) or set()) if read else set()
        except Exception as error:  # noqa: BLE001 - a body that could not be read is the push gate's to judge
            print(
                f"file-size: the body {body_file} could not be read, so the push gate "
                f"judges it: {type(error).__name__}: {error}".splitlines()[0]
            )
            refuse = False
        else:
            missing = {
                t: what
                for t, what in grew.items()
                if t not in declared or not policy_target(t)
            }
            refuse = True
            for target in sorted(set(grew) - set(missing)):
                print(f"file-size: {target}: {grew[target]}; declared in {body_file}.")
    if not missing:
        return 0
    warned: dict[str, str] = {}
    if refuse:
        try:
            carried = _carried(root, base_commit)
        except Exception as error:  # noqa: BLE001 - a commit this check could not scope is the push gate's to judge
            print(
                "file-size: the commit's files could not be listed, so the push gate "
                f"judges them: {type(error).__name__}: {error}".splitlines()[0]
            )
            carried = set()
        warned = {t: what for t, what in missing.items() if t not in carried}
        missing = {t: what for t, what in missing.items() if t in carried}
    else:
        warned, missing = missing, {}
    if warned:
        print(
            f"file-size WARNING (#10559): {len(warned)} file(s) grew past a size cap "
            f"from {base_commit[:12]} ({base}). The push is refused until each one "
            "is cleared; a cap's line goes in the PR body:"
        )
        for target, what in sorted(warned.items()):
            print(f"  {remedy(target, what)}")
    if not missing:
        print(SPLIT_HINT)
        return 0
    if body_file:
        print_unread_lines(body_file, {t for t in missing if policy_target(t)})
        print(
            f"file-size REFUSED (#10892): {len(missing)} file(s) grew past a size cap "
            f"from {base_commit[:12]} ({base}), and {BODY_ENV} ({body_file}) does not "
            "clear them; the push gate would refuse that body after its full run. "
            "Clear each one (a cap's line goes in the body), then commit again:"
        )
    elif absent:
        print(
            f"file-size REFUSED (#10892): {len(missing)} file(s) grew past a size cap "
            f"from {base_commit[:12]} ({base}), and {BODY_ENV} names {absent}, which "
            "does not exist (#11472). Clear each one (a cap's line goes in the body "
            "you write there), then commit again:"
        )
    else:
        print(
            f"file-size REFUSED (#10892): {len(missing)} file(s) grew past a size cap "
            f"from {base_commit[:12]} ({base}), and this agent commit (AGENT_TMP is set) "
            "names no PR body. Clear each one (a cap's line goes in the body file), "
            f"then commit again with {BODY_ENV}=<that file> (a WIP backup too: the "
            "guard refuses an agent's SKIP= on a commit, #11209):"
        )
    for target, what in sorted(missing.items()):
        print(f"  {remedy(target, what)}")
    print(SPLIT_HINT)
    return 1


def main(
    argv: list[str] | None = None,
    *,
    root: Path | None = None,
    render: Renderer | None = None,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--base",
        default="origin/main",
        help="Measure the change from the merge base of this revision and HEAD.",
    )
    parser.add_argument(
        "--pr-body-file",
        help="The PR body, read for File-Size-Exception lines when something grew.",
    )
    parser.add_argument(
        "--pr-body-html",
        help=(
            "The PR body as GitHub rendered it (POST /markdown), read instead of "
            "rendering --pr-body-file through gh: for a run with no token."
        ),
    )
    parser.add_argument(
        "--no-body-is-advisory",
        action="store_true",
        help=(
            "With no --pr-body-file, exit 4 rather than 1 when every refusal is "
            "one a File-Size-Exception line could clear. For a run before the PR "
            "exists; a body, when given, is judged as without this flag."
        ),
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="Print every measured file over the cap with its size; gates nothing.",
    )
    parser.add_argument(
        "--warn-at-commit",
        action="store_true",
        help=(
            "The commit-time hook: name each File-Size-Exception line the PR body "
            "will need, and print nothing when nothing grew. Exit 1 when the body "
            "(--pr-body-file, else PRISM_PR_BODY_FILE, else <clone>/.agent/pr-body.md) lacks "
            "one, or when AGENT_TMP "
            "is set and no body is given; otherwise a warning and exit 0."
        ),
    )
    parser.add_argument(
        "--root",
        type=Path,
        help=(
            "The tree to judge, when it is not this repository: a sister's checkout, "
            "as .github/workflows/reusable-file-size.yaml runs it (#10581)."
        ),
    )
    parser.add_argument(
        "--scope",
        action="append",
        help=(
            "A git pathspec the gate measures in place of SCOPE, repeatable: a tree "
            "laid out unlike this one names its own (#10581)."
        ),
    )
    parser.add_argument(
        "--defaults-from",
        type=Path,
        help=(
            "Core's checkout, for a --root tree that takes core's defaults: with no "
            f"{CAP_RELATIVE} it is held to core's 'cap' line, with no "
            f"{IGNORE_RELATIVE} it exempts nothing (#15855)."
        ),
    )
    args = parser.parse_args(argv)
    if args.scope:
        global SCOPE  # noqa: PLW0603  # the layout is the run's, read where SCOPE is read
        SCOPE = tuple(args.scope)
    tree = args.root or (root if root is not None else REPO_ROOT)
    if args.pr_body_html:
        render = rendered_from(Path(args.pr_body_html))
    try:
        if args.list:
            return list_main(tree, args.defaults_from)
        if args.warn_at_commit:
            return warn_at_commit(
                tree,
                args.base,
                commit_body_file(args.pr_body_file, os.environ, tree),
                agent=bool(os.environ.get("AGENT_TMP")),
                render=render,
            )
        return check_main(
            tree,
            args.base,
            args.pr_body_file,
            render,
            args.no_body_is_advisory,
            args.defaults_from,
        )
    except CouldNotJudge as error:
        sys.stderr.write(f"file-size: NOTHING WAS JUDGED -- {error}.\n")
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
