"""The verdicts ``mutant_run.py`` has already earned on a tree, kept so an identical row is not run twice (#12052).

A mutation row is judged by four things: its text (path, old, new), the
tests and pytest arguments that judge it, the content of the files under test, and
the content of the test files themselves. A run that repeats them all repeated a
verdict it already had, and mutation runs were the largest single CPU cost on the
agent hosts (``mutants`` rows in the heavy-lock history). So each KILLED and each
SURVIVED verdict is recorded under a key that names all four, and a later run on
the same tree reads it back instead of running pytest.

The key (:func:`row_key`):

* the row: ``path``, ``old``, ``new``, the tests it runs, the file's
  ``PYTEST_ARGS`` and ``BASELINE_RED``;
* the **tree** (:func:`tree_key`): the content of every tracked file and of every
  untracked file git does not ignore, as ``git add`` would store it. It is the
  content and not the commit, so a commit (or an amend) that changes no file keeps
  every record, and one byte changed anywhere drops them all;
* the **test files** (:func:`tests_key`): the bytes of every file the row names, read
  from disk, because a test file under an ignored path is not in the tree. A row
  that names a directory is never reused.

An ERROR (a timeout, a crash), a NOT-TESTED and a REFUSED verdict is never
recorded: each can be the host's state and not the row's. The record is one JSON
file in the checkout's git directory, so it dies with the clone and never reaches
a commit. An unreadable record is ignored and written over: a lost record costs a
re-run, never a wrong verdict.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess  # noqa: S404  # runs "git" with an argv list on the checkout, never a shell
import time
from collections.abc import Sequence
from pathlib import Path

STORE_NAME = "prism-mutant-verdicts.json"
KEPT_VERDICTS = ("KILLED", "SURVIVED")
MAX_ROWS = 4000  # the oldest records go first; a row costs ~300 bytes
_GITLINK = "160000"
_GONE = "<gone>"


def _git_status(root: Path, *args: str, stdin: str = "") -> tuple[int, str]:
    """Run git on the checkout: (exit status, stdout)."""
    done = subprocess.run(  # noqa: S603  # argv is "git", the checkout path and literal subcommands; no shell
        ["git", "-C", str(root), "--no-optional-locks", *args],  # noqa: S607  # "git" on PATH only reads here
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
        errors="surrogateescape",
    )
    return done.returncode, done.stdout


def _git(root: Path, *args: str, stdin: str = "") -> str:
    """Lenient: "" on a non-zero exit. For ``hash-object`` only, whose gaps ``_fallback`` fills."""
    code, out = _git_status(root, *args, stdin=stdin)
    return out if code == 0 else ""


def _blobs(root: Path, paths: Sequence[str]) -> dict[str, str]:
    """``git hash-object`` of each path as it is on disk now (``_GONE`` for one that is not there)."""
    found: dict[str, str] = {}
    readable = [p for p in paths if os.path.lexists(root / p) and "\n" not in p]
    out = _git(
        root, "hash-object", "--stdin-paths", stdin="".join(f"{p}\n" for p in readable)
    )
    found.update(zip(readable, out.split(), strict=False))
    for path in paths:
        if path not in found:
            found[path] = _fallback(root / path)
    return found


def _fallback(path: Path) -> str:
    """A digest for a path git could not hash (a name with a newline, a missing file)."""
    try:
        return "x" + hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return _GONE


def tree_key(root: Path) -> str:
    """One digest of the content of the tracked and untracked-not-ignored files.

    HEAD's tree is the base (blob ids, no file read). Every path ``git status``
    names (edited, staged, deleted, renamed or untracked) takes the blob git would
    store from the disk now, so the digest is the same before and after a commit of
    the same bytes and differs the moment one byte differs. If ``ls-tree`` or
    ``status`` exits non-zero (a repository with no commit has an empty base) the key is a random token, so the row runs again.

    Two limits: a skip-worktree or assume-unchanged entry is keyed as its committed
    bytes (``agent_clone`` never creates one); and host state outside the tree
    (installed venv packages, time, environment variables) is not in the key, which
    is acceptable for the purpose of skipping a re-run on the same checkout.
    """
    unborn = _git_status(root, "rev-parse", "--verify", "-q", "HEAD")[0] != 0
    code, listing = (
        (0, "") if unborn else _git_status(root, "ls-tree", "-r", "-z", "HEAD")
    )
    if code != 0:
        return os.urandom(16).hex()  # fail closed: an unreadable tree is never reused
    entries: dict[str, tuple[str, str]] = {}
    for record in listing.split("\0"):
        meta, _, path = record.partition("\t")
        fields = meta.split()
        if len(fields) == 3:
            entries[path] = (fields[0], fields[2])
    named: list[str] = []
    code, porcelain = _git_status(root, "status", "--porcelain=v1", "-z", "-uall")
    if code != 0:
        return os.urandom(16).hex()  # without the status the dirty files are unknown
    tokens = iter(porcelain.split("\0"))
    for token in tokens:
        if len(token) < 4:
            continue
        named.append(token[3:])
        if token[0] in "RC":
            entries.pop(next(tokens, ""), None)  # a rename's source path follows it
    named = [p for p in named if entries.get(p, ("", ""))[0] != _GITLINK]
    disk = _blobs(root, named)
    for path in named:
        if disk[path] == _GONE:
            entries.pop(path, None)
        else:
            executable = os.access(root / path, os.X_OK)
            entries[path] = ("100755" if executable else "100644", disk[path])
    digest = hashlib.sha256()
    for path in sorted(entries):
        mode, blob = entries[path]
        digest.update(f"{path}\0{mode}\0{blob}\n".encode("utf-8", "surrogateescape"))
    return digest.hexdigest()


def tests_key(root: Path, tests: Sequence[str]) -> str:
    """One digest of the bytes of the files a row's tests live in (``::node`` dropped).

    A test target that is a directory is not keyed: it takes a random token, so the
    row runs every time and never reuses (a lost reuse costs a run, a guessed key
    could serve a stale verdict).
    """
    digest = hashlib.sha256()
    for name in sorted({test.split("::", 1)[0] for test in tests}):
        target = root / name
        if target.is_dir():
            digest.update(os.urandom(16))
            continue
        digest.update(f"{name}\0".encode("utf-8", "surrogateescape"))
        digest.update(_fallback(target).encode())
    return digest.hexdigest()


def row_key(
    tree: str,
    tests: str,
    row: Sequence[str],
    tests_run: Sequence[str],
    pytest_args: Sequence[str],
    baseline_red: Sequence[str],
) -> str:
    """The record's key: ``row`` is (path, old, new); the rest is what judges it."""
    return hashlib.sha256(
        json.dumps(
            [
                tree,
                tests,
                list(row),
                list(tests_run),
                list(pytest_args),
                list(baseline_red),
            ]
        ).encode("utf-8", "surrogatepass")
    ).hexdigest()


class Verdicts:
    """The record file of one checkout."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.rows: dict[str, dict[str, str]] = {}
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            rows = loaded["rows"]
        except (OSError, ValueError, KeyError, TypeError):
            return  # absent or unreadable: start empty, the next record writes over it
        if isinstance(rows, dict):
            self.rows = {
                key: row
                for key, row in rows.items()
                if isinstance(row, dict) and row.get("verdict") in KEPT_VERDICTS
            }

    @classmethod
    def open(cls, git_dir: Path) -> Verdicts:
        return cls(git_dir / STORE_NAME)

    def find(self, key: str) -> dict[str, str] | None:
        return self.rows.get(key)

    def record(self, key: str, verdict: str, detail: str) -> None:
        if verdict not in KEPT_VERDICTS:
            return
        self.rows.pop(key, None)
        self.rows[key] = {
            "verdict": verdict,
            "detail": detail,
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        for old in list(self.rows)[: max(0, len(self.rows) - MAX_ROWS)]:
            del self.rows[old]
        scratch = self.path.with_name(f"{self.path.name}.{os.getpid()}.tmp")
        try:
            scratch.write_text(
                json.dumps({"version": 1, "rows": self.rows}), encoding="utf-8"
            )
            scratch.replace(self.path)
        except OSError:
            scratch.unlink(
                missing_ok=True
            )  # a record that cannot be kept costs a re-run
