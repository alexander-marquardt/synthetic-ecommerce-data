#!/usr/bin/env python3
"""Run one of prism's pull-request checks on a sister repository's tree (#16332).

    python3 <core>/.github/scripts/pr_quality.py plan <check> [--off TEXT]
    python3 <core>/.github/scripts/pr_quality.py run <check> --range A..B \\
        [--path P ...] [--repo OWNER/NAME --pr N] [--pr-body-file FILE] [--off TEXT]
    python3 <core>/.github/scripts/pr_quality.py pin <ruff|mypy>
    python3 <core>/.github/scripts/pr_quality.py baseline <ruff|mypy> \\
        --baseline FILE [--path P ...]

``.github/workflows/reusable-pr-quality.yaml`` runs one matrix leg per check, with
elastic/prism checked out at ``<core>``, outside the caller's tree. The working
directory is the caller's tree. Each check runs the code prism itself runs, from
that checkout, so a sister holds no copy:

* ``commit-message``: the commit-message surface of
  ``.github/scripts/audit_grep_diff.py``, the same entry as prism's commit-msg hook
  (invisible characters, customer names, the text tripwires), over the range.
* ``no-ai``: ``scripts/check_attribution.sh`` over the range.
* ``ruff``: ``ruff check`` and ``ruff format --check`` at the version core's
  ``uv.lock`` pins.
* ``mypy``: ``mypy`` at the version core's ``uv.lock`` pins, in the caller's
  environment.

``ruff`` and ``mypy`` read the caller's own configuration when its tree holds one
(``ruff.toml``, ``.ruff.toml``, ``mypy.ini``, ``.mypy.ini``, a ``[tool.ruff]`` or
``[tool.mypy]`` table in ``pyproject.toml``, a ``[mypy]`` section in
``setup.cfg``). A tree with none runs with the one core hosts in
``.github/sister-config/`` (#15855), so a sister carries a configuration only to
override core's. Each leg prints which one it read.
* ``prettier``: ``scripts/run_prettier_pinned.mjs --check``, prettier at the
  version core's ``search-ui/package-lock.json`` pins.
* ``mutants``: ``scripts/changed_line_mutants.py --gate`` over the range's base,
  mutating the added lines under each ``--path`` (``src`` and ``scripts`` by
  default) and running the caller's tests that name the module, in the caller's
  environment: a survivor fails the check.
* ``review-verdict``: ``.github/scripts/check_review_binding.py`` on pull request
  ``--pr`` of ``--repo``, its tier routes read from the caller's
  ``.github/review_verdict_tiers.json``: a head with no ARM verdict at the tier
  its paths need fails the check.
* ``dependency-lines``: ``.github/scripts/check_dependency_lines.py`` over the range
  and the pull request's body in ``--pr-body-file``: an added direct dependency or a
  changed base image with no ``Dependency:`` line citing a ruled name fails the check
  (#16294). The names are core's, from ``contributing/dependencies.md``.

A caller whose tree already has ruff or mypy findings lists them in a baseline
file instead of turning the check off (#16701). ``baseline <check>`` writes that
check's section of the file from the tree; ``run <check> --baseline FILE`` then
fails only on a finding the file does not list. A finding is keyed by its file, its
rule and a fingerprint: a hash of the rule and the finding's source line, stripped,
with no line number, so a line that moves keeps its entry, while a line that is
edited is a new finding; a notebook's line is read in its cell. ``ruff format``'s
``unformatted`` is keyed by its file alone. The baseline only shrinks: an entry
the range's base did not list fails, entries compared by file, rule and
fingerprint, a file the range renames (``git diff -M``) read under its new name.
A baseline the range renames, or a new path, is judged against every section the
base held for the check. Two cases may grow it: the base held no section for the
check anywhere (the range adopts it), or the section was rewritten at a new core
pin of the tool. The path is relative to the tree's root.

A caller turns a check off only with its reason, one ``<check>: <reason>`` line per
check in ``--off``. A line with no reason, or naming no check here, is refused
(exit 2), so an off always says why. ``plan`` writes ``run=true|false`` to
``$GITHUB_OUTPUT`` and, for an off check, its reason to the job summary.

Exit status: 0 the check passed or is off, 1 it found a defect, 2 a usage error, an
unreadable pin or a tool at a version other than core's pin.
The rule and the callers: Docs: sister-repo-gates.
"""

from __future__ import annotations

import argparse
import configparser
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from collections import Counter
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, NamedTuple

#: The checks, in the order the workflow's matrix runs them.
CHECKS = (
    "commit-message",
    "no-ai",
    "ruff",
    "mypy",
    "prettier",
    "mutants",
    "review-verdict",
    "dependency-lines",
)

#: Core's checkout: this file is ``<core>/.github/scripts/pr_quality.py``.
CORE = Path(__file__).resolve().parents[2]

#: The tools whose version core's ``uv.lock`` pins.
PINNED = ("ruff", "mypy")

#: The configs a caller's tree with none of its own runs ruff and mypy with (#15855).
SISTER_CONFIG = CORE / ".github" / "sister-config"


class ToolConfig(NamedTuple):
    """Where a tool's configuration lives: core's file, its flag, a tree's own."""

    core: str
    flag: str
    files: tuple[str, ...]
    cfg_section: str


#: Per tool, the places it reads a tree's own configuration from, as it finds them.
TOOL_CONFIGS = {
    "ruff": ToolConfig("ruff.toml", "--config", ("ruff.toml", ".ruff.toml"), ""),
    "mypy": ToolConfig("mypy.ini", "--config-file", ("mypy.ini", ".mypy.ini"), "mypy"),
}

#: The pins a standalone copy carries instead of core's ``uv.lock`` (sister_pr_quality.py).
TOOL_PINS = "tool-pins.lock"

#: The checks that read the commit range.
RANGED = ("commit-message", "no-ai", "mutants", "dependency-lines")

#: The directories ``mutants`` mutates when the caller names none.
MUTANT_DIRS = ("src", "scripts")

#: The caller's tier routes, which ``review-verdict`` reads.
TIERS_FILE = ".github/review_verdict_tiers.json"

#: The checks a caller's baseline covers (#16701).
BASELINED = ("ruff", "mypy")

#: ``ruff format``'s one finding per file, keyed by its file alone.
UNFORMATTED = "unformatted"

#: The strings each baseline entry holds.
ENTRY_FIELDS = ("file", "rule", "fingerprint", "message")

#: How a log line names this script, for the commands it prints.
SCRIPT = "python3 <core>/.github/scripts/pr_quality.py"

#: What clears a refusal about the baseline at the range's base. This leg judges
#: that base on every range, so no command run at the head clears it.
BASE_FIX = (
    "repair it on the base branch, in a PR that names this leg in the caller's "
    "`off` input until it merges"
)


class UsageError(Exception):
    """A refusal that is not a finding: exit 2."""


def parse_off(text: str) -> dict[str, str]:
    """``<check>: <reason>`` lines, as check -> reason. Blank lines are skipped."""
    off: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        check, sep, reason = line.partition(":")
        check, reason = check.strip(), reason.strip()
        if check not in CHECKS:
            raise UsageError(
                f"off line {line!r} names no check; the checks are {', '.join(CHECKS)}"
            )
        if not sep or not reason:
            raise UsageError(
                f"off line {line!r} gives no reason: write '{check}: <why this repository has nothing for it to read>'"
            )
        off[check] = reason
    return off


def pin(tool: str, lock: Path | None = None) -> str:
    """The version of ``tool`` that core's ``uv.lock`` pins.

    A standalone copy (``scripts/sister_pr_quality.py``) holds no core ``uv.lock``; its
    ``tool-pins.lock`` carries those entries, and is read when the file exists.
    """
    copied = CORE / TOOL_PINS
    lock = lock or (copied if copied.is_file() else CORE / "uv.lock")
    text = lock.read_text(encoding="utf-8")
    found = re.search(
        rf'^\[\[package\]\]\nname = "{re.escape(tool)}"\nversion = "([^"]+)"$',
        text,
        re.MULTILINE,
    )
    if not found:
        raise UsageError(f"{lock} pins no {tool}")
    return found.group(1)


def _tool_version(tool: str) -> str:
    """The version ``<tool> --version`` reports, or '' when it does not run."""
    try:
        out = subprocess.run(  # noqa: S603  # tool is "ruff" or "mypy", from PINNED, and "--version"
            [tool, "--version"], capture_output=True, text=True, check=False
        ).stdout
    except OSError:
        return ""
    found = re.search(r"(\d+\.\d+(?:\.\d+)?)", out)
    return found.group(1) if found else ""


def own_config(tool: str, root: Path) -> str:
    """Where ``root`` holds ``tool``'s own configuration, or '' when it holds none."""
    spec = TOOL_CONFIGS[tool]
    for name in spec.files:
        if (root / name).is_file():
            return name
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as err:
            raise UsageError(
                f"{pyproject} is not TOML ({err}), so whether it holds a [tool.{tool}] "
                f"table cannot be read; fix the file, then re-run"
            ) from err
        if tool in data.get("tool", {}):
            return f"pyproject.toml [tool.{tool}]"
    setup_cfg = root / "setup.cfg"
    if spec.cfg_section and setup_cfg.is_file():
        parser = configparser.ConfigParser()
        parser.read(setup_cfg, encoding="utf-8")
        if parser.has_section(spec.cfg_section):
            return f"setup.cfg [{spec.cfg_section}]"
    return ""


def tool_config(tool: str, root: Path | None = None) -> list[str]:
    """The arguments that point ``tool`` at core's configuration, or none (#15855).

    A tree with a configuration of its own keeps it. A standalone copy of this
    script has no core checkout beside it, so with no file there the tool keeps
    its built-in defaults. Each case prints the one the leg read.
    """
    spec = TOOL_CONFIGS[tool]
    own = own_config(tool, root or Path.cwd())
    core = SISTER_CONFIG / spec.core
    if own:
        print(
            f"{tool} reads this tree's own configuration, {own}; remove it to run "
            f"with core's .github/sister-config/{spec.core} (#15855)"
        )
        return []
    if not core.is_file():
        print(
            f"{tool} reads its built-in defaults: this tree holds no {tool} "
            f"configuration and {core} is absent"
        )
        return []
    print(
        f"{tool} reads core's .github/sister-config/{spec.core}, because this tree "
        f"holds no {tool} configuration of its own; add one to override it (#15855)"
    )
    return [spec.flag, str(core)]


def _require_pinned(tool: str) -> None:
    want, have = pin(tool), _tool_version(tool)
    if have != want:
        raise UsageError(
            f"{tool} {have or '(not on PATH)'} is not core's pin {want}; "
            f"install it with: uv tool install {tool}=={want}"
        )


def _call(argv: list[str]) -> int:
    print("+ " + " ".join(argv), flush=True)
    return subprocess.run(argv, check=False).returncode  # noqa: S603  # argv is built in run() from literals and the caller's own paths


def _commit_count(rng: str) -> int:
    out = subprocess.run(  # noqa: S603  # "git" with literal arguments and rng
        ["git", "rev-list", "--count", "--end-of-options", rng],  # noqa: S607  # "git" resolved on PATH
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        raise UsageError(f"git cannot resolve the range {rng!r}: {out.stderr.strip()}")
    return int(out.stdout.strip())


def _commit_message(rng: str) -> int:
    count = _commit_count(rng)
    messages = subprocess.run(  # noqa: S603  # "git" with literal arguments and rng
        ["git", "log", "--format=%B", "--end-of-options", rng],  # noqa: S607  # "git" resolved on PATH
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", suffix=".txt", delete=False
    ) as handle:
        handle.write(messages)
    try:
        return _call(
            [
                sys.executable,
                str(CORE / ".github" / "scripts" / "audit_grep_diff.py"),
                "--diff-file",
                os.devnull,
                "--commit-messages-file",
                handle.name,
                "--min-commits",
                str(max(count, 1)),
            ]
        )
    finally:
        os.unlink(handle.name)


def _mutants(rng: str, dirs: list[str]) -> int:
    _commit_count(rng)
    argv = [sys.executable, str(CORE / "scripts" / "changed_line_mutants.py")]
    argv += ["--root", ".", "--base", rng.split("..", 1)[0], "--gate"]
    for directory in dirs or MUTANT_DIRS:
        argv += ["--source-dir", directory]
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    return _call(argv + (["--summary", summary] if summary else []))


def _review_verdict(repo: str, pr: str) -> int:
    if not Path(TIERS_FILE).is_file():
        raise UsageError(
            f"review-verdict reads the caller's tier routes from {TIERS_FILE}, and this tree has none"
        )
    script = CORE / ".github" / "scripts" / "check_review_binding.py"
    return _call(
        [sys.executable, str(script), "--repo", repo, "--pr", pr]
        + ["--root", ".", "--tiers", TIERS_FILE]
    )


def _dependency_lines(rng: str, body_file: str) -> int:
    _commit_count(rng)
    base, _sep, head = rng.partition("..")
    script = CORE / ".github" / "scripts" / "check_dependency_lines.py"
    status = _call(
        [sys.executable, str(script), "--diff-range", f"{base}...{head}"]
        + ["--pr-body-file", body_file, "--tree", "."]
    )
    if status not in (0, 1):
        raise UsageError(
            f"dependency-lines judged nothing (exit {status}); the line above says why"
        )
    return status


class Finding(NamedTuple):
    """One ruff or mypy finding; a baseline keys it by file, rule and fingerprint."""

    file: str
    rule: str
    fingerprint: str
    line: int
    message: str

    def key(self) -> tuple[str, str, str]:
        return (self.file, self.rule, self.fingerprint)

    def entry(self) -> dict[str, str]:
        return {
            "file": self.file,
            "rule": self.rule,
            "fingerprint": self.fingerprint,
            "message": self.message,
        }


def fingerprint(rule: str, source: str) -> str:
    """The rule and the source line, stripped: no line number, so a moved line keeps it."""
    return hashlib.sha256(f"{rule}\n{source.strip()}".encode()).hexdigest()[:16]


def _source_lines(path: Path, cell: int | None) -> list[str]:
    """The file's lines, or a notebook cell's: ruff numbers a notebook's rows within its cell."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if cell is None:
        return text.splitlines()
    # ruff read the notebook, so it parses and has the cell; a cell's source is a
    # string or a list of lines, and "".join reads either.
    source = json.loads(text)["cells"][cell - 1]["source"]
    return "".join(source).splitlines()


def _finding(
    name: str,
    rule: str,
    line: int,
    message: str,
    sources: dict[tuple[str, int | None], list[str]],
    cell: int | None = None,
) -> Finding:
    path = Path(name).resolve()
    if path.is_relative_to(Path.cwd().resolve()):
        name = path.relative_to(Path.cwd().resolve()).as_posix()
    if (name, cell) not in sources:
        sources[(name, cell)] = _source_lines(path, cell)
    text = sources[(name, cell)]
    keyed = rule != UNFORMATTED and 0 < line <= len(text)
    source = text[line - 1] if keyed else ""
    return Finding(name, rule, fingerprint(rule, source), line, message)


def _tool_output(argv: list[str], ok: tuple[int, ...]) -> str:
    print("+ " + " ".join(argv), flush=True)
    done = subprocess.run(  # noqa: S603  # argv is built in findings() from literals and the caller's own paths
        argv, capture_output=True, text=True, check=False
    )
    if done.returncode not in ok:
        out = (done.stderr + done.stdout).strip()
        raise UsageError(f"{argv[0]} could not run (exit {done.returncode}): {out}")
    return done.stdout


def findings(check: str, paths: list[str]) -> list[Finding]:
    """The findings of ``check`` on ``paths``, read from the tool's JSON output."""
    sources: dict[tuple[str, int | None], list[str]] = {}
    if check == "mypy":
        mypy = ["mypy", "-O", "json", *tool_config("mypy"), *paths]
        out = _tool_output(mypy, (0, 1))
        rows = [json.loads(row) for row in out.splitlines() if row.startswith("{")]
        return [
            _finding(
                row["file"], row["code"] or "misc", row["line"], row["message"], sources
            )
            for row in rows
            if row["severity"] == "error"
        ]
    config = tool_config("ruff")
    lint = ["ruff", "check", "--output-format", "json", "--exit-zero", *config, *paths]
    rows = json.loads(_tool_output(lint, (0,)))
    form = ["ruff", "format", "--check", "--output-format", "json", *config, *paths]
    rows += json.loads(_tool_output(form, (0, 1)))
    return [
        _finding(
            row["filename"],
            row["code"] or "syntax-error",
            row["location"]["row"],
            row["message"],
            sources,
            row.get("cell"),
        )
        for row in rows
    ]


def _sections(text: str, where: str, fix: str = "") -> dict[str, Any]:
    """A baseline file: check -> {"version", "findings"}.

    ``fix`` is what clears a refusal; given none, it is the head's rewrite.
    """
    try:
        data = json.loads(text)
    except json.JSONDecodeError as err:
        raise UsageError(
            f"baseline {where} is not JSON ({err}); "
            + (fix or f"rewrite it with {SCRIPT} baseline <check> --baseline <file>")
        ) from err
    if not isinstance(data, dict):
        raise UsageError(
            f"baseline {where} is not a JSON object of check sections"
            + (f"; {fix}" if fix else "")
        )
    # One definition on every side the leg reads the caller's own file: a key
    # that names no check is refused, so no file passes the head that the base's
    # scan would not count (review of #17241 at 0eca80f).
    stray = sorted(set(data) - set(CHECKS))
    if stray:
        raise UsageError(
            f"baseline {where} holds keys that name no check ({', '.join(stray)}); "
            "a baseline holds only check sections, and no command rewrites another "
            "key: delete them by hand" + (f"; {fix}" if fix else "")
        )
    return data


def _section(
    data: dict[str, Any], check: str, where: str, fix: str
) -> dict[str, Any] | None:
    """``check``'s section of a baseline, checked entry by entry; None when it has none."""
    if check not in data:
        return None
    return _checked(data[check], check, where, fix)


def _rewrite_fix(check: str, baseline: str) -> str:
    """What clears a refusal about the baseline at the head: the command that rewrites it."""
    return f"rewrite it with: {SCRIPT} baseline {check} --baseline {baseline}"


def _shape_fault(section: Any, check: str) -> str:
    """Why ``section`` is no well-formed baseline section, or "" when it is one."""
    if not (
        isinstance(section, dict)
        and isinstance(section.get("version"), str)
        and isinstance(section.get("findings"), list)
    ):
        return (
            f'its {check} section is not an object with a "version" '
            'string and a "findings" list'
        )
    for index, entry in enumerate(section["findings"]):
        if not (
            isinstance(entry, dict)
            and all(isinstance(entry.get(field), str) for field in ENTRY_FIELDS)
        ):
            return (
                f"{check} entry {index} is not an object with the "
                f"strings {', '.join(ENTRY_FIELDS)}"
            )
    return ""


def _checked(section: Any, check: str, where: str, fix: str) -> dict[str, Any]:
    """A present section, entry by entry; a malformed one is refused with ``fix``."""
    fault = _shape_fault(section, check)
    if fault:
        raise UsageError(f"baseline {where}: {fault}; {fix}")
    checked: dict[str, Any] = section
    return checked


def _held(data: Any, check: str) -> Any:
    """``check``'s section of a file at the base shaped as a baseline's, or None.

    The shape is an object under ``check`` holding a "findings" list, whatever
    the file's other keys: a baseline merged with the leg off, with a stray key
    or a malformed section, is still one a range may move (review of #17241 at
    0eca80f).
    """
    held = data.get(check) if isinstance(data, dict) else None
    if isinstance(held, dict) and isinstance(held.get("findings"), list):
        return held
    return None


def _tree_path(baseline: str) -> str:
    """``baseline`` as a path from the tree's root; an absolute or escaping one is refused."""
    path = Path(baseline)
    if path.is_absolute() or ".." in path.parts:
        raise UsageError(
            f"baseline {baseline} is not a path inside the tree: name the committed file "
            "relative to the tree's root, e.g. .github/pr-quality-baseline.json"
        )
    return path.as_posix()


def _listed(section: dict[str, Any] | None) -> list[dict[str, str]]:
    found: list[dict[str, str]] = (section or {}).get("findings", [])
    return found


def _unlisted[T](
    items: Iterable[T], listed: Iterable[Any], key: Callable[[T], Any]
) -> list[T]:
    """The ``items`` whose key ``listed`` does not hold, each listed key used once."""
    left = Counter(listed)
    out: list[T] = []
    for item in items:
        if left[key(item)] > 0:
            left[key(item)] -= 1
        else:
            out.append(item)
    return out


def _entry_key(entry: dict[str, str]) -> tuple[str, str, str]:
    return (entry["file"], entry["rule"], entry["fingerprint"])


def _growth(
    check: str,
    head: dict[str, Any] | None,
    bases: list[dict[str, Any]],
    renames: dict[str, str],
) -> tuple[list[dict[str, str]], str]:
    """The entries ``head`` adds over ``bases``, by file, rule and fingerprint, or why none count.

    A base entry's file is read under the name ``renames`` gives it in the tree judged.
    """
    if not bases:
        return [], f"adopted in this range: the base lists no {check} section"
    version = (head or {}).get("version")
    if version == pin(check) and all(base["version"] != version for base in bases):
        return [], f"rewritten at core's new {check} pin {version}"
    have = [
        (renames.get(entry["file"], entry["file"]), entry["rule"], entry["fingerprint"])
        for base in bases
        for entry in _listed(base)
    ]
    return _unlisted(_listed(head), have, _entry_key), ""


def _git(argv: list[str]) -> str:
    done = subprocess.run(  # noqa: S603  # "git" with literal arguments and the range's ends
        ["git", *argv],  # noqa: S607  # "git" resolved on PATH
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        raise UsageError(f"git {argv[0]} failed: {done.stderr.strip()}")
    return done.stdout


def _at_base(base: str, path: str) -> str | None:
    """The file at ``path`` in commit ``base``, or None when the base has none."""
    try:
        return _git(["show", "--end-of-options", f"{base}:./{path}"])
    except UsageError:
        return None


def _base_sections(check: str, base: str, baseline: str) -> list[dict[str, Any]]:
    """``check``'s sections at the range's base: the baseline's own, else every baseline's.

    A range that renames the baseline, or points the input at another path, is
    judged against what the base listed, so only a base with no section anywhere
    reads as adoption. The baseline's own file at the base is refused when
    malformed, with ``BASE_FIX``. Another file counts when its ``check`` key
    holds an object with a "findings" list (``_held``), and is refused with
    ``BASE_FIX`` when that section is malformed; any other file is skipped,
    never refused, since it is no baseline.
    """
    # git 2.43 `grep` takes no `--end-of-options` before a revision, and its `-O`
    # runs a program, so a dash-led base is refused here.
    if base.startswith("-"):
        raise UsageError(f"the range's base {base} begins with `-`; give --range A..B")
    own = _at_base(base, baseline)
    if own is not None:
        where = f"{baseline} at the range's base"
        section = _section(_sections(own, where, BASE_FIX), check, where, BASE_FIX)
        if section is not None:
            return [section]
    out: list[dict[str, Any]] = []
    listing = subprocess.run(  # noqa: S603  # "git" with literal arguments and the range's base
        ["git", "grep", "-l", "-z", "-F", "-e", '"findings"', base, "--"],  # noqa: S607  # "git" resolved on PATH
        capture_output=True,
        text=True,
        check=False,
    )
    if listing.returncode > 1:
        raise UsageError(f"git grep failed: {listing.stderr.strip()}")
    for named in filter(None, listing.stdout.split("\0")):
        path = named.removeprefix(f"{base}:")
        try:
            data = json.loads(_at_base(base, path) or "")
        except ValueError:
            continue
        held = _held(data, check)
        if path != baseline and held is not None:
            out.append(_checked(held, check, f"{path} at the range's base", BASE_FIX))
    return out


def _renames(base: str, tip: str) -> dict[str, str]:
    """Each file renamed from ``base`` to ``tip`` (``git diff -M``), old name -> new name."""
    argv = ["diff", "-M", "-z", "--name-status", "--diff-filter=R"]
    out = _git([*argv, "--end-of-options", base, tip])
    fields = out.split("\0")
    return {fields[i + 1]: fields[i + 2] for i in range(0, len(fields) - 2, 3)}


def _write_command(check: str, baseline: str, paths: list[str]) -> str:
    named = "".join(f" --path {path}" for path in paths)
    return f"{SCRIPT} baseline {check} --baseline {baseline}{named}"


def _to_summary(lines: list[str]) -> None:
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.writelines(f"{line}\n" for line in lines)


def judge(check: str, paths: list[str], rng: str, baseline: str) -> int:
    """Fail on a finding ``baseline`` does not list, or on a baseline that grew over ``rng``."""
    _commit_count(rng)
    _require_pinned(check)
    if not Path(baseline).is_file():
        raise UsageError(
            f"baseline {baseline} is not in this tree; write it with: "
            f"{_write_command(check, baseline, paths)}, then commit it"
        )
    text = Path(baseline).read_text(encoding="utf-8")
    fix = _rewrite_fix(check, baseline)
    head = _section(_sections(text, baseline), check, baseline, fix)
    start = rng.partition("..")[0]
    bases = _base_sections(check, start, baseline)
    found = findings(check, paths)
    new = _unlisted(found, map(_entry_key, _listed(head)), Finding.key)
    # To the tree judged, not the range's tip: on pull_request that tree is the
    # merge ref, so a rename the base branch made after the branch point is not
    # read reversed (review of #17241 at 74b29ba, finding 1).
    renames = _renames(start, "HEAD")
    added, why = _growth(check, head, bases, renames)
    listed = len(_listed(head))
    at_base = sum(len(_listed(base)) for base in bases)
    for item in new:
        print(f"NEW {item.file}:{item.line}: {item.rule} {item.message}")
    for entry in added:
        print(f"ADDED {entry['file']}: {entry['rule']} {entry['message']}")
    fixed = listed - (len(found) - len(new))
    report = [
        f"pr-quality {check}: baseline {baseline} lists {listed} findings "
        f"(the range's base: {at_base if bases else 'none'}); "
        f"{len(new)} new, {fixed} fixed"
    ]
    if why:
        report.append(f"pr-quality {check}: the baseline may grow here: {why}")
    if new:
        report.append(
            f"pr-quality {check}: {len(new)} findings (NEW above) are not in the baseline: "
            "fix them. A finding on an edited line is new, since its fingerprint is the line's text"
        )
    if added:
        report.append(
            f"pr-quality {check}: the baseline gained {len(added)} entries (ADDED above) over "
            "the range's base, and it may only shrink: fix those findings and take the entries out"
        )
    if fixed > 0:
        report.append(
            f"pr-quality {check}: {fixed} entries are fixed; drop them with: "
            f"{_write_command(check, baseline, paths)}"
        )
    print("\n".join(report))
    _to_summary([f"### {report[0]}", *report[1:]])
    return 1 if new or added else 0


def write_baseline(check: str, paths: list[str], baseline: str) -> int:
    """Write ``check``'s section of ``baseline`` from the tree, keeping the other sections."""
    _require_pinned(check)
    target = Path(baseline)
    data = (
        _sections(target.read_text(encoding="utf-8"), baseline)
        if target.is_file()
        else {}
    )
    entries = [item.entry() for item in findings(check, paths)]
    entries.sort(key=lambda e: (e["file"], e["rule"], e["fingerprint"], e["message"]))
    data[check] = {"version": pin(check), "findings": entries}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        f"pr-quality baseline: wrote {len(entries)} {check} findings "
        f"at {check} {pin(check)} to {baseline}"
    )
    return 0


def run(
    check: str,
    rng: str,
    paths: list[str],
    repo: str = "",
    pr: str = "",
    baseline: str = "",
    body_file: str = "",
) -> int:
    """Run ``check`` on the tree in the working directory; its exit status."""
    if check == "mutants":
        return _mutants(rng, paths)
    if check == "review-verdict":
        return _review_verdict(repo, pr)
    if check == "dependency-lines":
        return _dependency_lines(rng, body_file)
    paths = paths or ["."]
    if baseline:
        return judge(check, paths, rng, baseline)
    if check == "commit-message":
        return _commit_message(rng)
    if check == "no-ai":
        _commit_count(rng)
        return _call(["bash", str(CORE / "scripts" / "check_attribution.sh"), rng])
    if check == "ruff":
        _require_pinned("ruff")
        config = tool_config("ruff")
        lint = _call(["ruff", "check", *config, *paths])
        form = _call(["ruff", "format", "--check", *config, *paths])
        return 1 if lint or form else 0
    if check == "mypy":
        _require_pinned("mypy")
        return _call(["mypy", *tool_config("mypy"), *paths])
    if check == "prettier":
        script = CORE / "scripts" / "run_prettier_pinned.mjs"
        return _call(["node", str(script), "--check", *paths])
    raise UsageError(f"no check {check!r}; the checks are {', '.join(CHECKS)}")


def plan(check: str, off: dict[str, str]) -> bool:
    """Whether ``check`` runs; an off check's reason goes to the job summary."""
    reason = off.get(check)
    output, summary = (
        os.environ.get("GITHUB_OUTPUT"),
        os.environ.get("GITHUB_STEP_SUMMARY"),
    )
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"run={'false' if reason else 'true'}\n")
    if reason:
        line = f"pr-quality {check}: OFF in this repository: {reason}"
        print(line)
        if summary:
            with open(summary, "a", encoding="utf-8") as handle:
                handle.write(f"### {line}\n")
    return reason is None


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "run"):
        cmd = sub.add_parser(name)
        cmd.add_argument("check")
        cmd.add_argument("--off", default="", help="<check>: <reason> lines")
        if name == "run":
            cmd.add_argument("--range", default="", dest="rng")
            cmd.add_argument("--path", action="append", default=[], dest="paths")
            cmd.add_argument("--repo", default="")
            cmd.add_argument("--pr", default="")
            cmd.add_argument("--pr-body-file", default="", help="dependency-lines only")
            cmd.add_argument("--baseline", default="", help="ruff and mypy only")
    sub.add_parser("pin").add_argument("tool", choices=PINNED)
    written = sub.add_parser("baseline")
    written.add_argument("check", choices=BASELINED)
    written.add_argument("--baseline", required=True, help="the file to write")
    written.add_argument("--path", action="append", default=[], dest="paths")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "pin":
            print(pin(args.tool))
            return 0
        if args.command == "baseline":
            baseline = _tree_path(args.baseline)
            return write_baseline(args.check, args.paths or ["."], baseline)
        if args.check not in CHECKS:
            raise UsageError(
                f"no check {args.check!r}; the checks are {', '.join(CHECKS)}"
            )
        off = parse_off(args.off)
        if args.command == "plan":
            plan(args.check, off)
            return 0
        if args.check in off:
            print(f"pr-quality {args.check}: OFF in this repository: {off[args.check]}")
            return 0
        if args.baseline and args.check not in BASELINED:
            raise UsageError(
                f"--baseline covers {' and '.join(BASELINED)}, not {args.check}"
            )
        if args.check in RANGED and not args.rng:
            raise UsageError(f"{args.check} needs --range")
        if args.baseline and not args.rng:
            raise UsageError(
                f"{args.check} --baseline needs --range: the baseline may only shrink "
                "over it, read at the range's base"
            )
        if args.check == "review-verdict" and not (args.repo and args.pr):
            raise UsageError("review-verdict needs --repo and --pr")
        if args.check == "dependency-lines" and not args.pr_body_file:
            raise UsageError(
                "dependency-lines needs --pr-body-file: the event names no pull request"
            )
        baseline = _tree_path(args.baseline) if args.baseline else ""
        status = run(
            args.check,
            args.rng,
            args.paths,
            args.repo,
            args.pr,
            baseline,
            args.pr_body_file,
        )
    except UsageError as err:
        print(f"pr-quality: {err}", file=sys.stderr)
        return 2
    print(f"pr-quality {args.check}: {'PASS' if status == 0 else 'FAIL'}")
    return 0 if status == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
