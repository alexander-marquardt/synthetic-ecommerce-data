"""The git reads the SI gates judge a change by: the merge base, and what it holds.

``scripts/check_si_examples.py --static`` and ``scripts/check_si_glossary_terms.py``
both judge the working tree against ``git merge-base <base> HEAD``. One copy of
these reads keeps their refusals the same: a ``--base`` that reads as an option,
a revision that does not resolve, and a base sharing no history are each
:class:`CouldNotJudge`, never an empty answer a gate would read as "no change".

Each gate also execs its merge base's own copy of itself, and that copy imports
this module by name. It gets THIS tree's copy, which is safe because nothing
here is a rule. A base copy that cannot import it (a change that renamed one of
these names) is any other base copy that does not import: the glossary gate
judges with its own rulebook alone and says so, and the examples gate refuses
as could-not-judge. So a rename here is a change to both gates' base reads.

:func:`base_entry` loads a merge base's own copy of a gate, for the gates that
run both rulebooks (Docs: gate-contract, section 3):
``scripts/check_gate_kinds.py``, ``scripts/check_docs_page_budget.py``,
``scripts/check_docs_page_structure.py`` and ``scripts/check_si_readability.py``.

:func:`renamed_from` is the rename read the docs page budget, the docs page
structure gate and the SI readability gate key a page's merge base copy by;
:func:`gone_from` names the pages the docs page structure gate still reads at the
merge base after the change deleted them.
"""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType


class CouldNotJudge(RuntimeError):
    """The merge base cannot be read, so nothing can be told new from old."""


class CouldNotLoad(RuntimeError):
    """The merge base's rulebook cannot be used; this one judges alone."""


def git(root: Path, *args: str) -> bytes:
    """``git -C root args`` with literal pathspecs; a failure is :class:`CouldNotJudge`."""
    done = subprocess.run(  # noqa: S603  # fixed argv: "git", the caller's root and the caller's own subcommands
        ["git", "--literal-pathspecs", "-C", str(root), *args],  # noqa: S607  # "git" resolved on PATH, as every gate here runs it
        capture_output=True,
        check=False,
    )
    if done.returncode != 0:
        stderr = done.stderr.decode("utf-8", errors="replace").strip()
        raise CouldNotJudge(f"git {args[0]} failed: {stderr or done.returncode}")
    return done.stdout


def holds(root: Path, rev: str, rel: str) -> bool:
    """``rev`` holds ``rel``. Asked of the object, not of a tree listing, so no
    path list is read here; ``rev`` is a merge base already resolved."""
    done = subprocess.run(  # noqa: S603  # fixed argv: "git", the caller's root and one object name
        ["git", "-C", str(root), "cat-file", "-e", "--end-of-options", f"{rev}:{rel}"],  # noqa: S607  # "git" resolved on PATH, as every gate here runs it
        capture_output=True,
        check=False,
    )
    return done.returncode == 0


def merge_base(root: Path, rev: str) -> str:
    """``git merge-base rev HEAD``, or :class:`CouldNotJudge`, never a guess.

    While a merge is in progress ``HEAD`` is still the branch's old tip, so it
    is the base the merge commit will have: that of ``rev`` and a merge of
    ``HEAD`` and ``MERGE_HEAD``. A merge of main is then measured from main,
    and a chapter main grew is not the branch's (#14538), as in
    ``check_file_size.merge_base`` (#12444).
    """
    if rev.startswith("-"):
        raise CouldNotJudge(f"--base {rev!r} would be read as an option")
    git(
        root,
        "rev-parse",
        "--verify",
        "--quiet",
        "--end-of-options",
        f"{rev}^{{commit}}",
    )
    merging = (
        root / git(root, "rev-parse", "--git-path", "MERGE_HEAD").decode().strip()
    ).is_file()
    heads = ("HEAD", "MERGE_HEAD") if merging else ("HEAD",)
    found = git(root, "merge-base", rev, *heads).decode().strip()
    if not found:
        raise CouldNotJudge(f"--base {rev} has no merge base with HEAD")
    return found


def renamed_from(root: Path, rev: str, pathspec: str) -> dict[str, str]:
    """``{new path: old path}`` for each file under ``pathspec`` renamed from ``rev``
    to the working tree. Git's default similarity decides; a file rewritten past it
    is a delete and an add."""
    fields = (
        git(
            root,
            "diff",
            "-M",
            "--name-status",
            "-z",
            "--diff-filter=R",
            "--end-of-options",
            rev,
            "--",
            pathspec,
        )
        .decode("utf-8")
        .split("\0")
    )
    return {
        fields[at + 2]: fields[at + 1]
        for at in range(0, len(fields) - 2, 3)
        if fields[at].startswith("R")
    }


def gone_from(root: Path, rev: str, pathspec: str) -> list[str]:
    """Each file under ``pathspec`` that ``rev`` holds and the working tree no longer
    holds at that path, the old name of a rename included (none is detected here)."""
    listed = git(
        root,
        "diff",
        "--no-renames",
        "--name-only",
        "-z",
        "--diff-filter=D",
        "--end-of-options",
        rev,
        "--",
        pathspec,
    )
    return [rel for rel in listed.decode("utf-8").split("\0") if rel]


def gone_texts(root: Path, rev: str, pathspec: str) -> dict[str, str]:
    """Each file under ``pathspec`` that ``rev`` holds and the working tree holds
    under no name, a rename's old name left out, as ``rev`` holds it."""
    renamed = set(renamed_from(root, rev, pathspec).values())
    return {
        rel: git(root, "show", "--end-of-options", f"{rev}:{rel}").decode(
            "utf-8", errors="replace"
        )
        for rel in gone_from(root, rev, pathspec)
        if rel not in renamed
    }


def base_entry(
    root: Path, rev: str, rel: str, entry: str, file: str
) -> Callable[..., list[str]]:
    """The function ``entry`` of the copy of ``rel`` that ``rev`` holds.

    ``file`` is the running copy's ``__file__``, so the base copy's sibling
    imports resolve to this tree's scripts. Loading the copy, or calling what
    this returns, raises :class:`CouldNotLoad`, and a base copy's ``sys.exit()``
    does not end the run. ``rev`` must hold ``rel``: ask :func:`holds` first."""
    source = git(root, "show", "--end-of-options", f"{rev}:{rel}")
    name = f"_{Path(rel).stem}_at_{rev}"
    module = ModuleType(name)
    module.__file__ = file
    sys.modules[name] = module
    try:
        exec(compile(source, f"{rev[:12]}:{rel}", "exec"), module.__dict__)  # noqa: S102  # the merge base's own copy of the calling gate
        found = getattr(module, entry)
    except (Exception, SystemExit) as error:
        raise CouldNotLoad(f"{rel} at {rev[:12]} failed: {error!r}") from error
    finally:
        del sys.modules[name]

    def run(*args: object) -> list[str]:
        try:
            return list(found(*args))
        except (Exception, SystemExit) as failure:
            raise CouldNotLoad(f"{rel} at {rev[:12]} failed: {failure!r}") from failure

    return run
