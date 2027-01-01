#!/usr/bin/env python3
"""The process-guard registry: its reader, its row validation and its page (#10361).

A process improvement with no guard is a measurement that was true once. The
registry records three things, in ``scripts/process_guards.json`` (the head) and
``scripts/process_guards.d/`` (one file per row and per metric, #11246):

* ``surface`` -- the path globs that are the process surface, recorded once.
  :func:`surface_globs` adds what is derived: every script the files listed
  under ``surface_scripts_named_by`` name, and every file a row names.
* guard rows -- one per improvement: the claim, the issue, the guard that fails
  when the improvement regresses, the CI step that runs that guard, the plant
  that must turn it red, the metric, and ``covers``: the paths the guard watches.
* self-guarded rows (``self_guarded: true``) -- paths whose own check already
  fails when they are wrong (a generated file, a ratchet baseline), with the
  command and the CI step that runs it. A change to such a path owes nothing.

:func:`integrity_problems` validates every row STATICALLY, with the standard
library only, so the gate (``.github/scripts/check_process_guard.py``) runs the
same validation without an install: the test is read by AST and the step from
the workflow's text. What that cannot see is on the generated page: it does not
run a plant, so it does not prove a guard bites (step 2 of #10361).
:func:`removed_rows` is the comparison that stops the registry shrinking without
a word (#15585): the rows a diff removes, renamed and split rows aside.
:func:`weakened_rows` is its other half: the rows kept under their id that lose
their guard or their plant, or flip to ``self_guarded``.

Usage
-----
    scripts/process_guards.py --render    # print the generated page
    scripts/process_guards.py --write     # write contributing/process-guards.md
    scripts/process_guards.py --check     # the page is current and every row is valid
    scripts/process_guards.py --rows [id] # print the row sections (not committed)
    scripts/process_guards.py --new-row <id>  # write a row file to fill in

A row is the file ``scripts/process_guards.d/rows/<id>.json`` and a metric is
``scripts/process_guards.d/metrics/<name>.json``: adding one adds a file and
edits no shared line, so two pull requests that each add a row merge without a
conflict. The committed page states nothing that depends on which rows exist
(no count, no per-row section), so it does not change when a row is added; the
rows are printed on demand by ``--rows``.
"""

from __future__ import annotations

import argparse
import ast
import functools
import json
import re
import sys
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = "scripts/process_guards.json"
#: The directory beside the head file that holds one file per row and per metric.
REGISTRY_DIR = "scripts/process_guards.d"
ROWS_SUBDIR = "rows"
METRICS_SUBDIR = "metrics"
DOC_PATH = "contributing/process-guards.md"

GUARD_KINDS = ("pytest", "ci-step", "runtime")
_ID_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")

#: Markers under which a test cannot fail the lane that runs it.
_OFF_MARKS = frozenset({"skip", "skipif", "xfail"})
#: Calls by which a test body switches itself off.
_OFF_CALLS = frozenset({"skip", "xfail"})

#: A ``scripts/`` path named in a file's text. The lookbehind keeps
#: ``.github/scripts/`` and ``search-ui/scripts/`` out; a leading ``./`` or
#: ``$VAR/`` is allowed for.
_SCRIPT_TOKEN_RE = re.compile(r"(?<![\w./-])(?:\./|\$\{?\w+\}?/)?(scripts/[\w./-]+)")
#: A ``.github/scripts/`` path: a gate's own script, which ``_SCRIPT_TOKEN_RE``
#: skips on purpose (it is part of the surface, not a ``scripts/`` file).
_GITHUB_SCRIPT_TOKEN_RE = re.compile(r"(?<![\w./-])(\.github/scripts/[\w./-]+)")
_RUN_KEY_RE = re.compile(r"^(\s*)(?:-\s+)?run\s*:\s*(.*)$")
_USES_KEY_RE = re.compile(r"^\s*(?:-\s+)?uses\s*:")
#: A sibling named through a directory variable, as the shell files under
#: ``scripts/`` name each other: ``"$SCRIPT_DIR/heavy_lock.py"``.
_SIBLING_TOKEN_RE = re.compile(r"\$\{?\w+\}?/([\w.-]+)")

Row = dict[str, Any]


class RegistryUnreadable(Exception):
    """The registry file is missing or is not the shape this module reads."""


@dataclass(frozen=True)
class Registry:
    """The registry as recorded: the surface, where scripts are named, the rows."""

    surface: tuple[str, ...]
    scripts_named_by: tuple[str, ...]
    rows: tuple[Row, ...]
    #: ``efficiency_metrics``: the names an ``Efficiency-Metric:`` line may use,
    #: each with where it is measured (``source``) and what it counts (``means``).
    metrics: tuple[Row, ...] = ()
    #: Ids of the rows and names of the metrics the head file holds inline, the
    #: layout before #11246: still read (a base tree can have it), refused on a head.
    inline: tuple[str, ...] = ()
    #: The names among ``inline`` that are metrics, not rows.
    inline_metrics: tuple[str, ...] = ()

    @property
    def metric_names(self) -> frozenset[str]:
        return frozenset(str(metric["name"]) for metric in self.metrics)

    @property
    def guards(self) -> tuple[Row, ...]:
        return tuple(row for row in self.rows if not is_self_guarded(row))

    @property
    def self_guarded(self) -> tuple[Row, ...]:
        return tuple(row for row in self.rows if is_self_guarded(row))


def is_self_guarded(row: Row) -> bool:
    return row.get("self_guarded") is True


def _strings(data: dict[str, Any], key: str, path: Path) -> tuple[str, ...]:
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise RegistryUnreadable(f"{path}: {key!r} must be a list of strings")
    return tuple(value)


def registry_dir(path: Path) -> Path:
    """The directory of row and metric files that sits beside the head ``path``."""
    return path.parent / Path(REGISTRY_DIR).name


def _read_objects(directory: Path, kind: str, key: str) -> list[Row]:
    """The JSON objects under ``directory``, in file-name order.

    Each file holds one object whose ``key`` is its file stem: a row moved or
    copied under another name would otherwise load twice, or under a name its
    reader never looks for.
    """
    if not directory.is_dir():
        return []
    for entry in sorted(directory.iterdir()):
        if entry.suffix != ".json" or not entry.is_file():
            raise RegistryUnreadable(
                f"{entry}: not a {kind} file (a top-level lower-case .json file is "
                "the only thing read here): rename it to <id>.json or remove it"
            )
    objects: list[Row] = []
    for file in sorted(directory.glob("*.json"), key=lambda f: f.stem):
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise RegistryUnreadable(f"{file}: {error}") from error
        if not isinstance(data, dict) or data.get(key) != file.stem:
            raise RegistryUnreadable(
                f"{file}: expected one {kind} object whose {key!r} is {file.stem!r}"
            )
        objects.append(data)
    return objects


def _refuse_strays(directory: Path) -> None:
    """Refuse an entry of ``directory`` that is neither ``rows`` nor ``metrics``.

    A row file one level up, or in a mistyped sibling (``row/``), is read by no
    one: it would leave the registry without a word, and its guard with it.
    """
    if not directory.is_dir():
        return
    for entry in sorted(directory.iterdir()):
        if entry.name not in (ROWS_SUBDIR, METRICS_SUBDIR) or not entry.is_dir():
            raise RegistryUnreadable(
                f"{entry}: not read (only {ROWS_SUBDIR}/<id>.json and "
                f"{METRICS_SUBDIR}/<name>.json under {directory} are): move it "
                f"into {ROWS_SUBDIR}/ or {METRICS_SUBDIR}/ under its own name, or remove it"
            )


def load_registry(path: Path) -> Registry:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise RegistryUnreadable(f"{path}: {error}") from error
    directory = registry_dir(path)
    _refuse_strays(directory)
    rows = _read_objects(directory / ROWS_SUBDIR, "row", "id")
    metrics = _read_objects(directory / METRICS_SUBDIR, "metric", "name")
    registry = parse_registry(text, path, rows, metrics)
    head = json.loads(text)
    if not rows and "rows" not in head:
        raise RegistryUnreadable(
            f"{directory / ROWS_SUBDIR}: no row files and no 'rows' in {path}: "
            "restore the rows/ directory (one <id>.json per row)"
        )
    if rows and not metrics and "efficiency_metrics" not in head:
        raise RegistryUnreadable(
            f"{directory / METRICS_SUBDIR}: no metric files and no "
            f"'efficiency_metrics' in {path}: restore the metrics/ directory "
            "(one <name>.json per metric)"
        )
    return registry


def parse_registry(
    text: str,
    path: Path,
    rows: Sequence[Row] = (),
    metrics: Sequence[Row] = (),
) -> Registry:
    """The registry ``text`` holds; ``path`` only names it in a refusal.

    ``rows`` and ``metrics`` are the objects of the files beside the head. The
    head may still hold ``rows`` and ``efficiency_metrics`` of its own (the
    layout before #11246, which a base tree can have): the two are joined,
    inline ones first.
    """
    try:
        data = json.loads(text)
    except ValueError as error:
        raise RegistryUnreadable(f"{path}: {error}") from error
    inline = data.get("rows", []) if isinstance(data, dict) else None
    if not isinstance(inline, list) or not all(isinstance(row, dict) for row in inline):
        raise RegistryUnreadable(
            f"{path}: expected an object with a 'rows' list of objects"
        )
    head_metrics = _metrics(data, path)
    inline_ids = tuple(
        [str(row.get("id")) for row in inline]
        + [str(metric["name"]) for metric in head_metrics]
    )
    inline_metric_names = tuple(str(metric["name"]) for metric in head_metrics)
    return Registry(
        _strings(data, "surface", path),
        _strings(data, "surface_scripts_named_by", path),
        (*inline, *rows),
        _metrics({"efficiency_metrics": [*head_metrics, *metrics]}, path),
        inline_ids,
        inline_metric_names,
    )


def layout_problems(registry: Registry) -> list[str]:
    """A row or metric held in the head file, where it must be a file of its own.

    A pull request that adds a row the old way (an object in ``rows`` of
    ``scripts/process_guards.json``) and merges main is told how to move it.
    """
    return [
        _layout_problem(name, name in registry.inline_metrics)
        for name in registry.inline
    ]


def _layout_problem(name: str, is_metric: bool) -> str:
    held = f"{name!r} is held in {REGISTRY_PATH}, the layout before #11246: "
    if is_metric:
        return (
            f"{held}create {REGISTRY_DIR}/{METRICS_SUBDIR}/{name}.json by hand "
            f"(the metric object, whose name is {name!r}) "
            f"and delete it from {REGISTRY_PATH}"
        )
    return (
        f"{held}move it to {REGISTRY_DIR}/{ROWS_SUBDIR}/{name}.json and delete it "
        f"from {REGISTRY_PATH}; `python3 scripts/process_guards.py --new-row {name}` "
        "writes the row file to paste the object into"
    )


def _metrics(data: dict[str, Any], path: Path) -> tuple[Row, ...]:
    """The ``efficiency_metrics`` list: unique ids, each with a source and a meaning."""
    metrics = data.get("efficiency_metrics", [])
    shape = f"{path}: 'efficiency_metrics' must be a list of {{name, source, means}}"
    if not isinstance(metrics, list):
        raise RegistryUnreadable(shape)
    names: set[str] = set()
    for metric in metrics:
        if not isinstance(metric, dict) or not all(
            isinstance(metric.get(key), str) and metric[key]
            for key in ("name", "source", "means")
        ):
            raise RegistryUnreadable(shape)
        if not _ID_RE.match(metric["name"]) or metric["name"] in names:
            raise RegistryUnreadable(
                f"{path}: metric name {metric['name']!r} is not a unique kebab-case id"
            )
        names.add(metric["name"])
    return tuple(metrics)


#: A pull request title of type ``perf``: ``perf: …``, ``perf(scope): …``, ``perf!: …``.
IMPROVEMENT_TITLE_RE = re.compile(r"perf(?:\([^)]*\))?!?:")
#: A label that marks an improvement: efficiency, churn, process, CI cost.
IMPROVEMENT_LABEL_RE = re.compile(r"efficien|churn|process|ci-cost", re.IGNORECASE)


def improvement_reasons(title: str, labels: Iterable[str]) -> tuple[str, ...]:
    """Why a pull request or issue with ``title`` and ``labels`` is an improvement.

    Empty when it is not one by its title or its labels. The process-guard
    check adds a third reason, a process-surface change, which only a diff shows.
    """
    reasons = ["title type perf"] if IMPROVEMENT_TITLE_RE.match(title.strip()) else []
    reasons += [
        f"label {label}" for label in labels if IMPROVEMENT_LABEL_RE.search(label)
    ]
    return tuple(reasons)


def load_rows(path: Path) -> list[Row]:
    return list(load_registry(path).rows)


# ---------------------------------------------------------------------------
# The surface
# ---------------------------------------------------------------------------


def _command_script(command: object) -> str:
    """The repository path a check command runs, or ``""``."""
    if not isinstance(command, str):
        return ""
    for token in command.split():
        token = token.removeprefix("./")
        if "/" in token and token.endswith((".py", ".sh")):
            return token
    return ""


def _part(row: Row, key: str) -> Row:
    """The object a row holds under ``key``, or an empty one."""
    value = row.get(key)
    return value if isinstance(value, dict) else {}


def guard_test_files(row: Row) -> tuple[str, ...]:
    """The test files ``row`` names as its guard and as its planted case."""
    guard, plant = _part(row, "guard"), _part(row, "plant")
    found: list[str] = []
    for ref in (guard.get("ref"), plant.get("existing")):
        if isinstance(ref, str) and "::" in ref:
            name = ref.split("::", 1)[0]
            if name not in found:
                found.append(name)
    return tuple(found)


def covered_globs(row: Row) -> tuple[str, ...]:
    """What ``row`` answers for: its ``covers`` and its own guard test files.

    A row's guard test is the file whose weakening the row exists to catch, so
    a change to it is answered by naming the row, never left to ``none``.
    """
    covers = row.get("covers")
    globs = (
        [g for g in covers if isinstance(g, str)] if isinstance(covers, list) else []
    )
    return (*globs, *(name for name in guard_test_files(row) if name not in globs))


def named_files(rows: Iterable[Row]) -> frozenset[str]:
    """Every file a row names: its test, its script, its literal ``covers``."""
    found: set[str] = set()
    for row in rows:
        guard, plant, check = (_part(row, key) for key in ("guard", "plant", "check"))
        for ref in (guard.get("ref"), plant.get("existing")):
            if isinstance(ref, str) and "::" in ref:
                found.add(ref.split("::", 1)[0])
        for name in (guard.get("script"), _command_script(check.get("command"))):
            if isinstance(name, str) and name:
                found.add(name)
        covers = row.get("covers")
        for glob in covers if isinstance(covers, list) else []:
            if isinstance(glob, str) and glob and not set("*?") & set(glob):
                found.add(glob)
    return frozenset(found)


def workflow_run_lines(text: str) -> list[str]:
    """The lines of a workflow that run something: ``run:`` steps and ``uses:``.

    A ``paths:`` filter, an ``env:`` value or a comment names a file without
    running it, so those lines are left out.
    """
    kept: list[str] = []
    block_indent: int | None = None
    for line in text.splitlines():
        if block_indent is not None:
            if not line.strip() or len(line) - len(line.lstrip()) > block_indent:
                kept.append(line)
                continue
            block_indent = None
        match = _RUN_KEY_RE.match(line)
        if match:
            kept.append(match.group(2))
            block_indent = line.index("run")  # the key's column, past any "- "
        elif _USES_KEY_RE.match(line):
            kept.append(line)
    return kept


@functools.cache
def _scripts_named(
    root: Path, named_by: tuple[str, ...], runs_only: bool = False
) -> frozenset[str]:
    found: set[str] = set()
    for pattern in named_by:
        for source in sorted(root.glob(pattern)):
            if not source.is_file():
                continue
            in_scripts = source.parent == root / "scripts"
            text = source.read_text(encoding="utf-8", errors="replace")
            in_workflow = source.relative_to(root).parts[:1] == (".github",)
            lines = (
                workflow_run_lines(text)
                if runs_only and in_workflow
                else text.splitlines()
            )
            for line in lines:
                if line.lstrip().startswith("#"):
                    continue
                tokens = [m.group(1) for m in _SCRIPT_TOKEN_RE.finditer(line)]
                if runs_only:
                    tokens += [
                        m.group(1) for m in _GITHUB_SCRIPT_TOKEN_RE.finditer(line)
                    ]
                if in_scripts:
                    tokens += [
                        f"scripts/{m.group(1)}"
                        for m in _SIBLING_TOKEN_RE.finditer(line)
                    ]
                for token in tokens:
                    for candidate in (token, token.rstrip(".")):
                        if (root / candidate).is_file():
                            found.add(candidate)
                            break
    return frozenset(found)


def scripts_named(registry: Registry, root: Path) -> frozenset[str]:
    """The files under ``scripts/`` that the gate and agent tooling names.

    Read from the non-comment lines of the files ``surface_scripts_named_by``
    lists (the workflows, the pre-commit configuration, the local gates, the
    agent library), one level deep: a script named only by another script is
    not found.
    """
    return _scripts_named(root, registry.scripts_named_by)


def scripts_run(registry: Registry, root: Path) -> frozenset[str]:
    """The scripts a workflow's ``run:`` or ``uses:`` step, or a local gate, runs.

    ``scripts_named`` without a workflow's ``paths:`` filters, so a data file a
    filter lists is no script a gate runs. ``.github/scripts/`` files count.
    """
    return _scripts_named(root, registry.scripts_named_by, True)


def surface_globs(registry: Registry, root: Path) -> tuple[str, ...]:
    """The whole process surface: what is recorded, plus what is derived."""
    derived = scripts_named(registry, root) | named_files(registry.rows)
    return (*registry.surface, REGISTRY_PATH, f"{REGISTRY_DIR}/**", *sorted(derived))


# ---------------------------------------------------------------------------
# Row validation: the test, by AST
# ---------------------------------------------------------------------------


@functools.cache
def _parsed(path: Path) -> ast.Module | None:
    try:
        return ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None


def _marks(node: ast.AST) -> Iterator[str]:
    """The ``X`` of every ``pytest.mark.X`` (or ``mark.X``) under ``node``."""
    for sub in ast.walk(node):
        if not isinstance(sub, ast.Attribute):
            continue
        holder = sub.value
        if (isinstance(holder, ast.Attribute) and holder.attr == "mark") or (
            isinstance(holder, ast.Name) and holder.id == "mark"
        ):
            yield sub.attr


def _scope_marks(body: Sequence[ast.stmt]) -> Iterator[str]:
    """Marks a ``pytestmark = ...`` assignment puts on everything in a scope."""
    for statement in body:
        targets: list[ast.expr] = []
        if isinstance(statement, ast.Assign):
            targets = statement.targets
        elif isinstance(statement, ast.AnnAssign):
            targets = [statement.target]
        if any(isinstance(t, ast.Name) and t.id == "pytestmark" for t in targets):
            yield from _marks(statement)


def _pytest_call(node: ast.AST) -> str:
    """``X`` when ``node`` is a call of ``pytest.X``, else ``""``."""
    if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
        return ""
    owner = node.func.value
    if isinstance(owner, ast.Name) and owner.id == "pytest":
        return node.func.attr
    return ""


def _asserts(test: ast.AST) -> bool:
    """Whether the test body can fail: an assertion that is not a constant, or
    a ``pytest.raises``."""
    for sub in ast.walk(test):
        if isinstance(sub, ast.Assert) and not isinstance(sub.test, ast.Constant):
            return True
        if _pytest_call(sub) == "raises":
            return True
    return False


#: How a row problem ends when the file the row names is not in the tree. A
#: diff that deletes or renames such a file is the usual cause, and the fix is
#: in the registry, so :func:`integrity_problems` appends it to these.
_ABSENT = "does not exist"
_NO_MATCH = "matches no file in the tree"


def ref_problem(root: Path, ref: object) -> str:
    """Why ``ref`` (``tests/<file>::[Class::]test``) cannot fail a lane, or ``""``."""
    if not isinstance(ref, str) or "::" not in ref:
        return f"{ref!r} is not a pytest node id (<file>::<test>)"
    test_file, *names = ref.split("::")
    if not test_file.startswith("tests/") or not test_file.endswith(".py"):
        return f"{test_file} is not a Python file under tests/"
    if not (root / test_file).is_file():
        return f"{test_file} {_ABSENT}"
    module = _parsed(root / test_file)
    if module is None:
        return f"{test_file} does not parse"
    # A parametrised test is named once per parameter, as ``<test>[...]``.
    names[-1] = names[-1].split("[", 1)[0]
    off = set(_scope_marks(module.body))
    body: Sequence[ast.stmt] = module.body
    for name in names[:-1]:
        group = next(
            (s for s in body if isinstance(s, ast.ClassDef) and s.name == name), None
        )
        if group is None:
            return f"{ref} is not a test of {test_file}"
        for decorator in group.decorator_list:
            off.update(_marks(decorator))
        off.update(_scope_marks(group.body))
        body = group.body
    node = next(
        (
            s
            for s in body
            if isinstance(s, ast.FunctionDef | ast.AsyncFunctionDef)
            and s.name == names[-1]
        ),
        None,
    )
    if node is None:
        return f"{ref} is not a test of {test_file}"
    for decorator in node.decorator_list:
        off.update(_marks(decorator))
    marked = sorted(off & _OFF_MARKS)
    if marked:
        return f"{ref} carries a {'/'.join(marked)} marker, so it cannot fail its lane"
    if any(_pytest_call(sub) in _OFF_CALLS for sub in ast.walk(node)):
        return (
            f"{ref} calls pytest.skip or pytest.xfail, so it cannot be relied on to run"
        )
    if not _asserts(node):
        return (
            f"{ref} has no assertion and no pytest.raises in its body "
            "('assert True' does not count)"
        )
    return ""


# ---------------------------------------------------------------------------
# Row validation: the CI step, by line
# ---------------------------------------------------------------------------


def _plain(value: str) -> str:
    """A YAML scalar with its quotes, expression braces and comment dropped."""
    value = value.split(" #", 1)[0].strip().strip("'\"").strip()
    if value.startswith("${{") and value.endswith("}}"):
        value = value[3:-2].strip()
    return value.lower()


#: A line that opens a step of any name; a named step's opening is one of these.
_NAME_LINE = re.compile(r"^\s*-\s+name:")

#: A workflow's non-blank, non-comment lines as ``(depth, line)``, and the
#: positions in them of the lines that open a step.
Indexed = tuple[list[tuple[int, str]], list[int]]


def _indexed(text: str) -> Indexed:
    """``text`` split once, so each step looked up in it scans only its openings."""
    kept = [
        (len(line) - len(line.lstrip()), line)
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    return kept, [at for at, (_, line) in enumerate(kept) if _NAME_LINE.match(line)]


def _bodies(indexed: Indexed, step: str) -> list[list[str]]:
    kept, openings = indexed
    opening = re.compile(r"^(\s*)-\s+name:\s*(['\"]?)" + re.escape(step) + r"\2\s*$")
    starts: dict[int, int] = {}  # position -> the indent of its dash
    for at in openings:
        matched = opening.match(kept[at][1])
        if matched is not None:
            starts[at] = len(matched.group(1))
    found: list[list[str]] = []
    for at, indent in starts.items():
        body: list[str] = []
        for after in range(at + 1, len(kept)):
            depth, line = kept[after]
            if depth <= indent or after in starts:
                break
            body.append(line)
        found.append(body)
    return found


def step_bodies(text: str, step: str) -> list[list[str]]:
    """The non-comment lines of every step named ``step``, one list per step.

    Line-based: a step is found by a ``- name: <step>`` line that OPENS it, and
    runs to the next line indented no deeper than its dash, or to the next
    opening of a step of the same name.
    """
    return _bodies(_indexed(text), step)


#: A job's call of a workflow in this repository: ``uses: ./.github/workflows/<file>``.
_LOCAL_CALL = re.compile(
    r"^\s*uses:\s*\./(\.github/workflows/[\w.-]+\.ya?ml)\s*$", re.M
)


def _workflow_text(root: Path, workflow: str) -> str:
    """The text a row's ``workflow`` names; for ``ci.yaml``, with the files it calls.

    A ``ci.yaml`` job may live in a local workflow ``ci.yaml`` calls (#15719), so a
    ``ci.yaml`` row's step is looked for in each file reached through a local
    ``uses:`` as well, each file once. The calls are found by a line match, not
    ``scripts/ci_workflows.py``: the gate runs under a bare ``python3`` with no
    project packages, and a step is found by its text anyway.
    """
    if workflow != ".github/workflows/ci.yaml":
        return (root / workflow).read_text(encoding="utf-8")
    files = [root / workflow]
    texts: list[str] = []
    for path in files:  # grows as each file's local calls are found
        text = path.read_text(encoding="utf-8")
        texts.append(text)
        called = (root / rel for rel in _LOCAL_CALL.findall(text))
        files.extend(path for path in called if path not in files)
    return "\n".join(texts)


def step_problem(
    root: Path,
    workflow: object,
    step: object,
    read: dict[str, Indexed],
    runs: str = "",
) -> str:
    """Why the named step cannot fail its job, or ``""``.

    ``runs`` is a script path the step's lines must name (a self-guarded row's
    check); empty for a guard row, whose lane is not read for the test it runs.
    ``read`` holds each workflow already read and indexed in this pass: the
    registry's rows name ``ci.yaml`` and the files it calls ~100 times, and
    reading them once per row timed the gate's real-registry test out (#16156).
    """
    if not isinstance(workflow, str) or not isinstance(step, str) or not step:
        return "the CI step needs a 'workflow' path and a 'step' name"
    if not workflow.startswith(".github/workflows/"):
        return f"{workflow} is not under .github/workflows/"
    path = root / workflow
    if not path.is_file():
        return f"{workflow} {_ABSENT}"
    if workflow not in read:
        read[workflow] = _indexed(_workflow_text(root, workflow))
    bodies = _bodies(read[workflow], step)
    if not bodies:
        return f"{workflow} has no step named {step!r}"
    for body in bodies:
        if not body:
            continue
        keys = min(len(line) - len(line.lstrip()) for line in body)
        for line in body:
            if len(line) - len(line.lstrip()) != keys or ":" not in line:
                continue
            key, value = line.strip().split(":", 1)
            if key == "continue-on-error" and _plain(value) != "false":
                return f"step {step!r} of {workflow} carries continue-on-error, so its failure is ignored"
            if key == "if" and _plain(value) == "false":
                return f"step {step!r} of {workflow} is switched off (if: false)"
    if runs and not any(runs in line for body in bodies for line in body):
        return f"step {step!r} of {workflow} does not run {runs}"
    return ""


# ---------------------------------------------------------------------------
# Row validation
# ---------------------------------------------------------------------------


def _matches_a_file(root: Path, glob: str) -> bool:
    """Whether ``glob`` matches a file under ``root``.

    A trailing ``**`` means everything beneath; ``Path.glob`` yields only
    directories for it, so it is asked for the files instead.
    """
    pattern = f"{glob}/*" if glob.endswith("**") else glob
    try:
        return any(path.is_file() for path in root.glob(pattern))
    except (ValueError, NotImplementedError):
        # An absolute or malformed pattern names nothing in the tree.
        return False


def _row_problems(row: Row, root: Path, read: dict[str, Indexed]) -> Iterator[str]:
    claim = row.get("claim")
    if not isinstance(claim, str) or not claim.strip():
        yield "the claim is empty"
    issue = row.get("issue")
    if not isinstance(issue, int) or isinstance(issue, bool) or issue <= 0:
        yield "the issue must be a positive issue number"
    covers = row.get("covers")
    if (
        not isinstance(covers, list)
        or not covers
        or not all(isinstance(glob, str) and glob.strip() for glob in covers)
    ):
        yield "'covers' must be a non-empty list of path globs"
    else:
        for glob in covers:
            if not _matches_a_file(root, glob):
                yield f"covers: {glob!r} {_NO_MATCH}"
    plant = row.get("plant")
    description = plant.get("description") if isinstance(plant, dict) else None
    if not isinstance(description, str) or not description.strip():
        yield "the plant has no description"

    if is_self_guarded(row):
        check = row.get("check")
        if "guard" in row or not isinstance(check, dict):
            yield "a self-guarded row carries a 'check' and no 'guard'"
            return
        script = _command_script(check.get("command"))
        if not script:
            yield "check: the command names no script (a .py or .sh path)"
        elif not (root / script).is_file():
            yield f"check: the script {script!r} {_ABSENT}"
        else:
            found = step_problem(
                root, check.get("workflow"), check.get("step"), read, script
            )
            if found:
                yield f"check: {found}"
        return

    metric = row.get("metric")
    if metric is not None and (not isinstance(metric, str) or not metric.strip()):
        yield "the metric must be a sentence or null"
    guard = row.get("guard")
    kind = guard.get("kind") if isinstance(guard, dict) else None
    if not isinstance(guard, dict) or kind not in GUARD_KINDS:
        yield f"the guard kind must be one of {', '.join(GUARD_KINDS)}"
        return
    if kind == "runtime":
        runtime = guard.get("script")
        if not isinstance(runtime, str) or not (root / runtime).is_file():
            yield f"guard: the script {runtime!r} {_ABSENT}"
    if kind != "ci-step":
        found = ref_problem(root, guard.get("ref"))
        if found:
            yield f"guard: {found}"
    found = step_problem(root, guard.get("workflow"), guard.get("step"), read)
    if found:
        yield f"guard: {found}"
    existing = plant.get("existing") if isinstance(plant, dict) else None
    if existing is not None:
        found = ref_problem(root, existing)
        if found:
            yield f"plant: {found}"


def integrity_problems(rows: Sequence[Row], root: Path) -> list[str]:
    """Every way a row is not a guard that can fail; empty when all are valid."""
    problems: list[str] = []
    seen: set[str] = set()
    read: dict[str, Indexed] = {}  # each workflow once per call (#16156)
    for index, row in enumerate(rows):
        row_id = row.get("id")
        label = (
            f"row {row_id!r}"
            if isinstance(row_id, str) and row_id
            else f"row #{index + 1}"
        )
        if not isinstance(row_id, str) or not _ID_RE.match(row_id):
            problems.append(
                f"{label}: the id must be lower-case words joined by hyphens"
            )
        elif row_id == "none":
            problems.append(
                f"{label}: 'none' is the declaration for no guard and cannot be a row id"
            )
        elif row_id in seen:
            problems.append(f"{label}: the id is used by an earlier row")
        else:
            seen.add(row_id)
        fix = f"; edit or remove {label} in {REGISTRY_DIR}/{ROWS_SUBDIR}/ in this PR"
        problems += [
            f"{label}: {problem}"
            + (fix if problem.endswith((_ABSENT, _NO_MATCH)) else "")
            for problem in _row_problems(row, root, read)
        ]
    return problems


def _held(row: Row) -> tuple[object, object, object]:
    """What a row holds against a regression: its guard or check, and its plant."""
    return row.get("guard"), row.get("check"), _part(row, "plant").get("existing")


def removed_rows(
    base: Registry, head: Registry, deleted: Iterable[str]
) -> tuple[str, ...]:
    """The ids of the ``base`` rows whose file is in ``deleted`` and that no new row replaces.

    A gone row was renamed or split, not removed, when a row whose id is new at
    ``head`` holds the same whole ``guard`` (a self-guarded row: ``check``) and
    the same ``plant.existing``. One new row stands in for one gone row, so two
    rows folded into one leave one removed. A row that was at the base under its
    own id stands in for none: it held its guard before.
    """
    gone_files = frozenset(deleted)
    base_ids = {row.get("id") for row in base.rows}
    new = [row for row in head.rows if row.get("id") not in base_ids]
    removed: list[str] = []
    for row in base.rows:
        row_id = str(row.get("id"))
        if f"{REGISTRY_DIR}/{ROWS_SUBDIR}/{row_id}.json" not in gone_files:
            continue
        heir = next((other for other in new if _held(other) == _held(row)), None)
        if heir is None:
            removed.append(row_id)
        else:
            new.remove(heir)
    return tuple(removed)


#: What a row weakened in place lost, as :func:`weakened_rows` names it.
FLIPPED = "it is flipped to self_guarded"
GUARD_GONE = "its guard is gone"
PLANT_GONE = "its plant.existing is gone"


def _holder(row: Row) -> object:
    """What holds a row: its ``guard``, a self-guarded row's ``check``."""
    return row.get("check" if is_self_guarded(row) else "guard")


def _has_plant(row: Row) -> bool:
    existing = _part(row, "plant").get("existing")
    return isinstance(existing, str) and bool(existing.strip())


def weakened_rows(base: Registry, head: Registry) -> tuple[tuple[str, str], ...]:
    """Each row kept under its id from ``base`` to ``head`` that lost a hold, with what.

    A kept row is weakened when it flips to ``self_guarded``, when what holds it
    (its ``guard``, a self-guarded row's ``check``) is gone, or when its
    ``plant.existing`` is gone. A row that keeps both, or gains one, is not; a
    guard swapped for another and a narrowed ``covers`` are not compared.
    """
    kept = {row.get("id"): row for row in head.rows}
    weakened: list[tuple[str, str]] = []
    for row in base.rows:
        # A gone row is read against itself and loses nothing: removed_rows owns it.
        after = kept.get(row.get("id"), row)
        lost: list[str] = []
        if is_self_guarded(after) and not is_self_guarded(row):
            lost.append(FLIPPED)
        elif isinstance(_holder(row), dict) and not isinstance(_holder(after), dict):
            lost.append(GUARD_GONE)
        if _has_plant(row) and not _has_plant(after):
            lost.append(PLANT_GONE)
        if lost:
            weakened.append((str(row.get("id")), " and ".join(lost)))
    return tuple(weakened)


# ---------------------------------------------------------------------------
# The generated page
# ---------------------------------------------------------------------------


def _step_cell(holder: Row) -> str:
    return f'step "{holder["step"]}" of `{holder["workflow"]}`'


def _guard_cell(guard: Row) -> str:
    kind = guard["kind"]
    if kind == "ci-step":
        return f"CI {_step_cell(guard)}"
    if kind == "runtime":
        return (
            f"run-time refusal by `{guard['script']}`, proven by `{guard['ref']}`, "
            f"run by {_step_cell(guard)}"
        )
    return f"`{guard['ref']}`, run by {_step_cell(guard)}"


def _globs(globs: Iterable[str]) -> str:
    return ", ".join(f"`{glob}`" for glob in globs)


#: The issue that holds the criterion for passing ``--enforce`` in CI.
ENFORCE_ISSUE = 10408


def render_improvement_lines(registry: Registry) -> list[str]:
    """The page's section on the ``Guard:`` and ``Efficiency-Metric:`` lines."""
    return [
        "## What an improvement pull request owes (#10361 step 4)",
        "",
        "An improvement is a pull request whose title has type `perf`, that carries a",
        "label matching `efficien`, `churn`, `process` or `ci-cost`, or that changes",
        "the process surface above (a pin-only diff excepted). Its body carries, in",
        "plain text on lines of their own:",
        "",
        "- `Guard: <ref>[, <ref>]`: what fails if the improvement regresses. A ref is",
        "  a test node id (`tests/test_x.py::test_y`: the file holds `def test_y`), a",
        "  test module (`tests/**/test_*.py`), a search-ui vitest file whole",
        "  (`search-ui/**/*.test.ts(x)`, no `::`, #11541), a workflow under",
        "  `.github/workflows/`, a script a workflow or the local gates run, or a row id of this page. A",
        "  template, CODEOWNERS or a JSON file fails nothing and is refused.",
        "  Text after a dash (`—`, `–` or `--`) with a space on each side is a",
        "  note and is not read. The line is written `Guard: <path>::<Class> — <note>`:",
        "  a ref holds no space, no prose and no `and`, so prose before the dash, or",
        '  after a comma, is refused ("one reference per comma", #12452). The refusal,',
        "  `pr_open.py draft` and the impl brief print this form, and every other",
        "  refusal of a ref (no such file, not a guard, no such test) ends with one",
        "  accepted line to copy (#11552). `open` and `edit`",
        "  refuse a body with no `pr-body-for` line and add none (a body that names no",
        "  branch may be another agent's): `draft` writes it, and a hand-written body",
        "  carries `<!-- pr-body-for: branch=<branch> -->`.",
        "  A ref is read bare, in one pair of backticks, or with",
        "  its underscores escaped: a bare `__tests__` renders as bold and is matched",
        "  as the directory it was written as (#12018), and `pr_open.py` reads the same.",
        "- `Efficiency-Metric: <name> <before> -> <after> measured-by: <command>`, with a",
        "  registered name (listed below) and two values that each hold a digit, or",
        "  `Efficiency-Metric: none — <reason>` (six distinct words of three letters",
        "  or more). The figures must be measured and the line ends with the command that",
        "  printed them (#11466): an estimate, a proxy, a line count, a figure with no",
        "  `measured-by:` clause or one with no command is refused (#11431). The judge",
        "  cannot re-run the command (the registered sources are prose or run on the host),",
        "  so the clause is what a reviewer checks against the diff. Write the `none` form",
        "  when nothing was measured:",
        "  an invented figure is worse than none, because the ratchet reads these lines.",
        "  A refused metric line prints both forms with a worked example each.",
        "  `python3 .github/scripts/check_process_guard.py --list-metrics` prints the",
        "  names with what each counts; a refused metric line points to it.",
        "",
        "The `Check process-surface changes name their guard` step reads the title and",
        "the labels live. A line that is written wrongly (a guard that names nothing in",
        "the tree, an unknown metric, a malformed line, a lower-case key) fails the step,",
        "and fails it on every pull request that carries it, improvement or not, on the",
        "pull-request run and in the merge group alike (#11184: a body edited after",
        "opening must not reach the queue with a line the queue refuses). `Guard: none`",
        "is the one line that follows the title and the labels, which both runs read live.",
        "A MISSING line fails it when the title or a label marks the improvement; when",
        "only the surface does, it is a warning annotation, and review holds it",
        "(`contributing/review.md` item 3: a missing guard is BLOCKING), and only",
        "then is `Guard: none — <reason>` accepted. Every run prints one",
        "`improvement-lines-summary:` line (`reasons`, `guard`, `metric`) for the",
        "weekly count. Preflight passes no title and does not judge these lines.",
        "",
        "The metric names are one file each under",
        f"`{REGISTRY_DIR}/{METRICS_SUBDIR}/` (the ratchet and the token watch report",
        "under these names), so the page does not list them: adding a metric adds a",
        "file and moves no line of this page.",
        "`python3 .github/scripts/check_process_guard.py --list-metrics` prints each",
        "name with what it counts and where it is measured.",
        "",
    ]


def render(registry: Registry) -> str:
    """The page text, emitted already in the form prettier leaves unchanged.

    The pre-commit hook runs prettier on ``contributing/*.md`` after
    ``--write``, and ``--check`` compares bytes, so a line prettier would
    rewrite makes the committed page fail ``--check``. Prettier strips the
    padding spaces inside an inline code span (`` ` — ` `` becomes
    `` `—` ``), so no line here puts a space at either edge of a code span.
    """
    lines = [
        f"<!-- GENERATED by scripts/process_guards.py --write from {REGISTRY_PATH}. Do not edit by hand. -->",
        "",
        "# Process guards",
        "",
        "A process improvement ships with a deterministic guard that fails when the",
        'improvement regresses (#10361). The rule is `CONTRIBUTING.md` -> "Process',
        'improvements travel with their guard". This page is the registry, generated',
        f"from `{REGISTRY_PATH}` and `{REGISTRY_DIR}/`: the process surface, then what a",
        "pull request owes. It states nothing that depends on which rows exist.",
        "",
        "## The process surface",
        "",
        "A changed path is on the surface when it matches one of:",
        "",
        *[f"- `{glob}`" for glob in registry.surface],
        f"- `{REGISTRY_PATH}`",
        f"- `{REGISTRY_DIR}/**`",
        "- every file under `scripts/` named on a non-comment line of: "
        + _globs(registry.scripts_named_by)
        + " (read one level deep: a script named only by another script is not found)",
        "- every file a row names: its test, its script, and each `covers`",
        "  entry that is a plain path.",
        "",
        "`pyproject.toml` is taken whole: telling its gate-configuring tables from the",
        "rest needs the base content of each hunk, which the check does not read.",
        "",
        "## What a pull request owes",
        "",
        "`.github/scripts/check_process_guard.py`, a step of the `audit-grep` job, reads",
        "the changed paths, drops the ones the diff deletes, and sorts every other",
        "changed surface path into one of five classes. A deleted path owes no line,",
        "but deleting or renaming a file a row names obliges the same pull request to",
        f"edit or remove that row in `{REGISTRY_DIR}/{ROWS_SUBDIR}/`: a row that names a file no",
        "longer in the tree is an invalid row, and the step fails on it whatever the",
        "body says. The classes:",
        "",
        "1. a **self-guarded** row covers it (nothing to write: its own check",
        "   already fails when it is wrong);",
        "2. the body carries `Process-Guard: <row id>`, in plain text on its own line,",
        "   for a guard row whose `covers` matches the path (a row also covers its own",
        "   guard test files). Several ids separated by commas, and several lines, are",
        "   allowed; a row id that covers no changed path is refused by name;",
        "3. the body carries `Process-Guard: none — <reason>` for a path NO guard row",
        "   covers: the dash, then a reason that names each such path in plain text",
        "   and holds, beside the paths and any placeholders, at least six distinct",
        "   words of three letters or more. It answers only for the paths it names; a",
        "   path a guard row covers still owes that row by id, and a `none` that",
        "   answers for no changed path is refused. The check prints an accepted",
        "   `none` as a WARNING with the reason and the paths; in CI the same",
        "   sentence is an annotation on the run, and in preflight a WARN row;",
        "4. it is **guarded in this diff**: a script (`.py`, `.sh`, `.mjs`, `.js`,",
        "   `.ts`) no line answers for, whose path a test file the same diff adds or",
        "   changes (`tests/**/test_*.py`) names whole. Nothing is owed and no row is",
        "   written for it;",
        "5. it is **uncovered**: none of the above.",
        "",
        f"**The step is advisory (#{ENFORCE_ISSUE}).** An uncovered path is a warning",
        "annotation naming the path and the row ids that would cover it, and the step",
        "passes. It fails only on what the author wrote wrongly: an invalid registry",
        "row, an unsound line, or a declared row that covers no changed path (the",
        "refusal names that row and says to remove it from the `Process-Guard:` line,",
        "or to list a row that covers a path still uncovered). It also fails on a row",
        "the diff removes with no line for it, as below. With",
        "`--enforce` an uncovered path fails too; neither CI nor preflight passes that",
        f"flag, and #{ENFORCE_ISSUE} holds the criterion for turning it on.",
        "`python3 scripts/process_guard_replay.py --limit 60` makes the measurement",
        "that criterion asks for: it sorts the last merged pull requests with the",
        "check's own functions against today's registry, as if each body declared",
        "every row that covers a path it owes, and prints how many `--enforce` would",
        "refuse and on which paths.",
        "",
        "Every run prints one line opening with `process-guard-summary:`,",
        "as `key=value` fields: `mode` (advisory or enforce), `branch` (what decided",
        "the run), `surface` (changed surface paths), `owed` (those no self-guarded",
        "row answers for), then `covered`, `guarded_in_diff`, `uncovered` and `none`,",
        "which partition `owed`, with `uncovered` split into",
        "`uncovered_row_undeclared` (a row covers the path and the body did not",
        "declare it) and `uncovered_no_row`. A run decided before the paths are sorted",
        "prints `surface` and `owed` only, and a run that could not judge (exit 3)",
        "prints `mode` and `branch=could-not-judge` alone. A body whose text holds no",
        "`process-guard:` in any case is read as declaring nothing and is not sent to",
        "the Markdown API, so an outage there costs only the pull requests that",
        "declare a line.",
        "",
        "When the registry itself is in the diff, the surface is the union of the one",
        "the base of the range records and the one the head records, so a pull request",
        "cannot take a path off the surface and change it in the same diff.",
        "",
        "**The registry does not shrink without a word (#15585).** When the diff",
        f"deletes a row file of `{REGISTRY_DIR}/{ROWS_SUBDIR}/`, the rows at the base of the",
        "range are compared with the rows at the head, and a row that is gone fails the",
        "step, with or without `--enforce`, unless the body carries one line for it, in",
        "plain text on its own line:",
        "`Process-Guard-Exception: <row id> — <reason>`, the reason holding at least six",
        "distinct words of three letters or more beside the row id. The refusal prints",
        "the line to paste, and an accepted line is printed as a WARNING. A row that is",
        "renamed or split is not a removal: a row whose id is new at the head holds the",
        "same whole `guard` (a self-guarded row: `check`) and the same `plant.existing`.",
        "One new row stands in for one gone row, so a rename that also changes the guard,",
        "its step or its plant owes the line. So does a row kept under its id that",
        "loses its `guard` (or `check`) or `plant.existing`, or flips to `self_guarded`.",
        "",
        "A warning names each path nothing covers and the row ids that would. A change",
        f"to `{REGISTRY_PATH}` or to this page is a surface change like any other, and",
        "no self-guarded row answers for either: the body is read. Every row of the",
        "registry at the pull request's head is validated on every run, whatever the",
        "diff touches, and an invalid row is refused whatever the body says.",
        "",
        "A line counts only where GitHub renders it as plain text: not in a code span,",
        "a fence, an HTML comment, a block quote, `<details>` or struck text. The key is",
        "exact and case-sensitive, and a row id is matched whole.",
        "A path in backticks inside a `none` reason is a code span, so the line names",
        "no path: write the path bare (the refusal says so, #10858).",
        "",
        "One diff shape owes nothing: a diff whose only surface change is the version",
        "or sha on existing `uses:` lines of workflow files.",
        "",
        *render_improvement_lines(registry),
        "## What a row is checked for",
        "",
        "Statically, from the tree, with nothing run: the test file and the test exist",
        "(read by AST); the test body holds an assertion that is not a constant, or a",
        "`pytest.raises`; it carries no skip, skipif or xfail marker and does not call",
        "`pytest.skip`; the row names the workflow step that runs the guard, and that",
        "step exists, has no `continue-on-error` and no `if: false`; every `covers`",
        "glob matches at least one file; the plant is described; a self-guarded row's",
        "command names a script that exists and that its step runs; ids are unique.",
        "",
        "One more rule is held by a test and not by this check (#11370): every",
        "literal `covers` path of a pytest row is named, by its full repo-relative",
        "path, in a string constant of that row's guard test files (a comment, a bare",
        "file name or a longer path does not name it). Rows that predate it sit in a",
        "pinned list in `tests/test_process_guard_covers_name_the_guard_test_11370.py`",
        "that only shrinks. A path the test does not name belongs in a row whose test",
        "does.",
        "",
        "## What this does not check",
        "",
        "- **It does not run plants.** A valid row has a guard that exists and can",
        "  fail, not one that was seen to fail under its plant. `gate-plants` runs",
        "  them nightly.",
        "- **It does not prove a guard bites on THIS change.** `covers` is by path, not",
        "  by hunk: a row that covers a file is accepted for any edit to that file.",
        "- **It does not read the lane for the test.** A guard row names the step that",
        "  runs its test; the check confirms the step, not that the step selects it.",
        "- **It does not read rule prose.** `CONTRIBUTING.md`, `contributing/review.md`,",
        "  `CLAUDE.md` and the pages under `contributing/` are off the surface, this",
        "  generated page excepted: a row is matched by path, so no row could answer",
        "  for one edit to a rule page and not the next. A rule written only in prose,",
        "  with no gate, is therefore not seen here. Markdown under `.github/` is on",
        "  the surface, because `.github/**` is taken whole: the pull-request",
        "  template, the issue templates and `CODEOWNERS` are files GitHub acts on.",
        "- **Guarded in this diff is a text match.** It says a changed test names the",
        "  script's path, not that the test exercises the script.",
        "- **A swapped guard, or a surface narrowed by anything but the `surface`",
        "  list, is judged on the head alone:** a kept row's other guard or plant, a",
        "  narrowed `covers`, a script a workflow stops naming.",
        "- **`none` is allowed.** Its reason, like a `Process-Guard-Exception:` one, is",
        "  a claim a reviewer judges; the check makes it visible in the log. Counting",
        "  and ratcheting those lines is step 3 of #10361.",
        "- **A step is read by line, not as YAML.** A step whose `name:` is not its",
        "  first key is not found, and the row is refused.",
        "",
        "## Where the rows are",
        "",
        f"One file per row, `{REGISTRY_DIR}/{ROWS_SUBDIR}/<row id>.json`, and one per",
        f"metric, `{REGISTRY_DIR}/{METRICS_SUBDIR}/<name>.json`. Adding a row adds a",
        "file and edits no line another pull request edits, and this page states no",
        "count and no per-row section, so it does not change when a row is added:",
        "two pull requests that each add a row neither conflict nor leave this page",
        "stale when stacked (#11246). The row sections are rendered on demand:",
        "",
        "- `python3 scripts/process_guards.py --rows` prints every row, guard rows",
        "  first, then the self-guarded rows; `--rows <row id>` prints one.",
        "- `python3 scripts/process_guards.py --new-row <row id>` writes a row file",
        "  to fill in; `python3 scripts/process_guards.py --check` validates them.",
        "",
        f"The loader reads nothing else under `{REGISTRY_DIR}/`: a file or directory",
        f"beside `{ROWS_SUBDIR}/` and `{METRICS_SUBDIR}/`, a row file whose id is not its name,",
        "and an empty `rows/` or `metrics/` are each refused by path (#11278).",
        "",
    ]
    return "\n".join(lines)


def render_rows(registry: Registry, only: str | None = None) -> str:
    """The row sections, printed on demand and never committed (#11246).

    ``only`` limits the output to the one row with that id.
    """
    guards, self_guarded = registry.guards, registry.self_guarded
    planted = sum(1 for row in guards if row["plant"].get("existing"))
    lines: list[str] = []
    if only is None:
        lines += [
            f"## The {len(guards)} guard rows",
            "",
            f"{planted} of {len(guards)} name a planted case that already exists in the tree.",
            "",
        ]
    for row in guards:
        if only not in (None, row["id"]):
            continue
        plant = row["plant"]
        existing = plant.get("existing")
        lines += [
            f"### `{row['id']}`",
            "",
            f"- **Claim:** {row['claim']}",
            f"- **Issue:** #{row['issue']}",
            f"- **Covers:** {_globs(covered_globs(row))}",
            f"- **Guard:** {_guard_cell(row['guard'])}",
            f"- **Plant:** {plant['description']}"
            + (
                f" Existing case: `{existing}`."
                if existing
                else " No planted case in the tree yet."
            ),
            f"- **Metric:** {row['metric'] or 'none'}",
            "",
        ]
    if only is None:
        lines += [
            f"## The {len(self_guarded)} self-guarded rows",
            "",
            "A change to a path below owes no declaration.",
            "",
        ]
    for row in self_guarded:
        if only not in (None, row["id"]):
            continue
        check = row["check"]
        lines += [
            f"### `{row['id']}`",
            "",
            f"- **Claim:** {row['claim']}",
            f"- **Issue:** #{row['issue']}",
            f"- **Covers:** {_globs(covered_globs(row))}",
            f"- **Check:** `{check['command']}`, run by {_step_cell(check)}",
            f"- **Plant:** {row['plant']['description']}",
            "",
        ]
    return "\n".join(lines)


#: What ``--new-row`` writes: every key a guard row holds, to be filled in.
ROW_TEMPLATE: Row = {
    "claim": "",
    "issue": 0,
    "covers": [],
    "guard": {
        "kind": "pytest",
        "ref": "tests/test_x.py::test_y",
        "workflow": ".github/workflows/ci.yaml",
        "step": "pytest ES-free (--noconftest)",
    },
    "plant": {"description": "", "existing": None},
    "metric": None,
    "judges": "delta",
    "inputs": [],
    "entry": "",
}


def row_file_text(row: Row) -> str:
    """A row as its file holds it: sorted by nothing, two-space indent, one newline."""
    return json.dumps(row, indent=2, ensure_ascii=False) + "\n"


def row_path(root: Path, row_id: str) -> Path:
    return root / REGISTRY_DIR / ROWS_SUBDIR / f"{row_id}.json"


def new_row(root: Path, row_id: str) -> int:
    """Write ``<REGISTRY_DIR>/rows/<row_id>.json`` to fill in; never overwrite one."""
    if not _ID_RE.match(row_id):
        sys.stderr.write(f"process-guards: {row_id!r} is not a kebab-case row id\n")
        return 2
    target = row_path(root, row_id)
    if target.exists():
        sys.stderr.write(f"process-guards: {target} exists; edit it instead\n")
        return 2
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(row_file_text({"id": row_id, **ROW_TEMPLATE}), encoding="utf-8")
    print(f"process-guards: wrote {target.relative_to(root)}; fill it in, then --check")
    return 0


def main(argv: list[str] | None = None, *, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--render", action="store_true", help="print the generated page")
    mode.add_argument("--write", action="store_true", help=f"write {DOC_PATH}")
    mode.add_argument("--check", action="store_true", help="page current, rows valid")
    mode.add_argument(
        "--rows",
        nargs="?",
        const="",
        metavar="ID",
        help="print the row sections (all, or the row ID); they are not committed",
    )
    mode.add_argument("--new-row", metavar="ID", help="write a row file to fill in")
    parser.add_argument("--root", type=Path, default=None, help="the tree to read")
    args = parser.parse_args(argv)
    base = root if root is not None else args.root or REPO_ROOT

    if args.new_row is not None:
        return new_row(base, args.new_row)
    try:
        registry = load_registry(base / REGISTRY_PATH)
    except RegistryUnreadable as error:
        sys.stderr.write(f"process-guards: NOTHING WAS JUDGED -- {error}\n")
        return 3
    problems = layout_problems(registry) + integrity_problems(registry.rows, base)
    if problems:
        sys.stderr.write(
            f"process-guards: {len(problems)} row problem(s) in {REGISTRY_DIR}/:\n"
            + "".join(f"  {problem}\n" for problem in problems)
        )
        return 1
    if args.rows is not None:
        shown = render_rows(registry, args.rows or None)
        if not shown:
            sys.stderr.write(f"process-guards: no row {args.rows!r}\n")
            return 2
        sys.stdout.write(shown)
        return 0
    page = render(registry)
    target = base / DOC_PATH
    if args.render:
        sys.stdout.write(page)
        return 0
    if args.write:
        target.write_text(page, encoding="utf-8")
        print(f"process-guards: wrote {DOC_PATH} ({len(registry.rows)} rows)")
        return 0
    if not target.is_file() or target.read_text(encoding="utf-8") != page:
        sys.stderr.write(
            f"process-guards: {DOC_PATH} is not what {REGISTRY_PATH} generates. "
            "Run: python3 scripts/process_guards.py --write\n"
        )
        return 1
    print(
        f"process-guards: {DOC_PATH} is current and {len(registry.rows)} rows are valid."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
