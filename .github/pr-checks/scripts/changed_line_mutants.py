#!/usr/bin/env python3
"""Changed-line mutation job: the mutants a pull request's added lines leave alive (#10028).

A new test can pass and still pin nothing. ``red-commit-proof`` shows a test
FAILS on the red commit; this shows the code it covers is PINNED: it mutates
only the lines a pull request adds in non-test Python (a comparison flipped, an
``and`` made ``or``, a ``not`` dropped, a constant bumped, a ``return`` value
replaced by ``None``), runs the tests that mention the changed module, and lists
each mutant every test let live as ``file:line`` and the mutation.

    uv run python scripts/changed_line_mutants.py --base origin/main --summary "$GITHUB_STEP_SUMMARY"

It is advisory: a survivor never fails the job (exit 0), because a mutant can be
equivalent to the line it replaces and a reviewer, not a gate, judges that. A
sister repository's ``mutants`` leg of ``reusable-pr-quality.yaml`` runs it with
``--gate`` (#16332): there a survivor, or a run that could not judge every mutant
it planned, exits 1. ``--source-dir`` names the directories it mutates (prism's
``scripts`` and ``packages`` by default; a sister's ``src`` and ``scripts``). It
reuses ``scripts/mutant_run.py`` for everything that runner already does well
(journal and restore, a baseline before the first mutant, the assertion-only
verdict), through a generated mutants file, so no second runner can fail silently.

What it leaves out, and says so in the summary ("not run"): mutants past the cap
(``--max-mutants``), and mutants of a module no Elasticsearch-free test mentions,
since the job has no cluster.
"""

from __future__ import annotations

import argparse
import ast
import io
import re
import subprocess  # noqa: S404  # runs mutant_run.py with an argv list, never a shell
import sys
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent))

import added_lines  # noqa: E402  # a sibling script: the one reader of a change's added lines

MAX_TESTS = 8
MAX_MUTANTS = 60
_SURVIVED = re.compile(r"^SURVIVED\s+(\S+?):", re.MULTILINE)
_VERDICT = re.compile(
    r"^(?:KILLED|SURVIVED|ERROR|NOT-TESTED|REFUSED)\s+(\S+?):", re.MULTILINE
)

# operator -> (its source text, the text that replaces it)
_COMPARE: dict[type[ast.cmpop], tuple[str, str]] = {
    ast.Eq: ("==", "!="),
    ast.NotEq: ("!=", "=="),
    ast.Lt: ("<", ">="),
    ast.LtE: ("<=", ">"),
    ast.Gt: (">", "<="),
    ast.GtE: (">=", "<"),
    ast.In: ("in", "not in"),
    ast.NotIn: ("not in", "in"),
    ast.Is: ("is", "is not"),
    ast.IsNot: ("is not", "is"),
}
_BOOL: dict[type[ast.boolop], tuple[str, str]] = {
    ast.And: ("and", "or"),
    ast.Or: ("or", "and"),
}
_ARITH: dict[type[ast.operator], tuple[str, str]] = {
    ast.Add: ("+", "-"),
    ast.Sub: ("-", "+"),
}


@dataclass(frozen=True)
class Mutation:
    """One change: ``old`` occurs exactly once in the file and becomes ``new``."""

    line: int
    old: str
    new: str
    description: str


@dataclass(frozen=True)
class Survivor:
    path: str
    line: int
    description: str


@dataclass(frozen=True)
class _Edit:
    line: int
    start: int
    end: int
    new: str
    description: str


#: The directories prism's own run mutates.
SOURCE_DIRS = ("scripts", "packages")


def is_mutable_path(path: str, dirs: Sequence[str] = SOURCE_DIRS) -> bool:
    """True for Python under one of ``dirs`` that is not a test or a conftest."""
    name = PurePosixPath(path).name
    under = any(path.startswith(d.strip("/") + "/") for d in dirs)
    if not name.endswith(".py") or not under:
        return False
    return not (
        name.startswith("test_") or name.endswith("_test.py") or name == "conftest.py"
    )


def is_test_path(path: str) -> bool:
    return path.startswith("tests/") and PurePosixPath(path).name.startswith("test_")


class _Text:
    """A source text and the offsets of its lines, as ``ast`` numbers them."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.lines = io.StringIO(source, newline="").readlines()
        self.starts = [0]
        for line in self.lines:
            self.starts.append(self.starts[-1] + len(line))

    def offset(self, lineno: int, col: int) -> int:
        """The character offset of an ``ast`` position (``col`` counts UTF-8 bytes)."""
        line = self.lines[lineno - 1]
        return self.starts[lineno - 1] + len(line.encode("utf-8")[:col].decode("utf-8"))

    def span(self, node: ast.expr) -> tuple[int, int]:
        # A parsed expression always carries its end position.
        return (
            self.offset(node.lineno, node.col_offset),
            self.offset(cast(int, node.end_lineno), cast(int, node.end_col_offset)),
        )

    def line_of(self, offset: int) -> int:
        """The 0-based index of the line holding ``offset``."""
        low, high = 0, len(self.lines) - 1
        while low < high:
            middle = (low + high + 1) // 2
            if self.starts[middle] <= offset:
                low = middle
            else:
                high = middle - 1
        return low

    def line_end(self, index: int) -> int:
        """The offset of line ``index``'s end, its terminator left out."""
        return self.starts[index] + len(self.lines[index].rstrip("\r\n"))

    def count(self, low: int, high: int) -> int:
        """How many offsets the piece ``[low, high)`` starts at, overlaps included."""
        piece = self.source[low:high]
        found, at = 0, self.source.find(piece)
        while at != -1:
            found += 1
            at = self.source.find(piece, at + 1)
        return found

    def unique_around(self, start: int, end: int) -> tuple[int, int]:
        """The smallest piece holding ``[start, end)`` that occurs once in the source.

        The runner refuses an ``old`` found twice. The piece grows from the span
        to its lines, then a line up and a line down at a time; the whole source
        occurs once, so the loop ends.
        """
        if self.count(start, end) == 1:
            return start, end
        first, last = self.line_of(start), self.line_of(max(end - 1, start))
        low, high = self.starts[first], self.line_end(last)
        while self.count(low, high) != 1:
            if first == 0 and last == len(self.lines) - 1:
                return 0, len(self.source)
            first, last = max(first - 1, 0), min(last + 1, len(self.lines) - 1)
            low, high = self.starts[first], self.line_end(last)
        return low, high


def _between(
    text: _Text, left: ast.expr, right: ast.expr, pattern: str
) -> tuple[int, int] | None:
    """Where ``pattern`` sits between two operands: the gap holds the operator and nothing else."""
    low, high = text.span(left)[1], text.span(right)[0]
    found = re.compile(pattern).search(text.source, low, high)
    return (found.start(), found.end()) if found else None


def _word(operator: str) -> str:
    body = r"\s+".join(re.escape(part) for part in operator.split())
    return rf"\b{body}\b" if operator[0].isalpha() else body


def _edits(text: _Text, tree: ast.AST) -> list[_Edit]:
    in_fstring = {
        id(sub)
        for node in ast.walk(tree)
        if isinstance(node, ast.JoinedStr)
        for sub in ast.walk(node)
    }
    edits: list[_Edit] = []

    def operator(
        left: ast.expr, right: ast.expr, line: int, old: str, new: str
    ) -> None:
        place = _between(text, left, right, _word(old))
        if place:
            edits.append(_Edit(line, place[0], place[1], new, f"`{old}` -> `{new}`"))

    for node in ast.walk(tree):
        if id(node) in in_fstring:
            continue
        if isinstance(node, ast.Compare):
            operands = [node.left, *node.comparators]
            for index, op in enumerate(node.ops):
                old, new = _COMPARE[type(op)]
                operator(
                    operands[index],
                    operands[index + 1],
                    operands[index + 1].lineno,
                    old,
                    new,
                )
        elif isinstance(node, ast.BoolOp):
            old, new = _BOOL[type(node.op)]
            for left, right in zip(node.values, node.values[1:], strict=False):
                operator(left, right, right.lineno, old, new)
        elif isinstance(node, ast.BinOp) and type(node.op) in _ARITH:
            old, new = _ARITH[type(node.op)]
            operator(node.left, node.right, node.right.lineno, old, new)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            start, end = text.span(node)
            low, high = text.span(node.operand)
            edits.append(
                _Edit(node.lineno, start, end, text.source[low:high], "dropped `not`")
            )
        elif isinstance(node, ast.Constant):
            start, end = text.span(node)
            if isinstance(node.value, bool):
                new = str(not node.value)
            elif type(node.value) is int:
                new = str(node.value + 1)
            else:
                continue
            edits.append(
                _Edit(
                    node.lineno,
                    start,
                    end,
                    new,
                    f"`{text.source[start:end]}` -> `{new}`",
                )
            )
        elif (
            isinstance(node, ast.Return)
            and node.value is not None
            and not (isinstance(node.value, ast.Constant) and node.value.value is None)
        ):
            start, end = text.span(node.value)
            edits.append(
                _Edit(node.lineno, start, end, "None", "`return` value -> `None`")
            )
    return edits


def mutations(source: str, lines: frozenset[int]) -> list[Mutation]:
    """Each mutation of the code on the given 1-based ``lines``; nothing when the file does not parse."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return []
    text = _Text(source)
    found: list[Mutation] = []
    seen: set[str] = set()
    for edit in sorted(
        _edits(text, tree), key=lambda e: (e.line, e.start, e.end, e.new)
    ):
        if edit.line not in lines:
            continue
        low, high = text.unique_around(edit.start, edit.end)
        old = source[low:high]
        new = source[low : edit.start] + edit.new + source[edit.end : high]
        mutation = Mutation(edit.line, old, new, edit.description)
        result = apply(source, mutation)
        if result != source and result not in seen:
            seen.add(result)
            found.append(mutation)
    return found


def apply(source: str, mutation: Mutation) -> str:
    """``source`` with the mutation's single ``old`` replaced; unchanged when ``old`` is absent."""
    at = source.find(mutation.old)
    if at < 0:
        return source
    return source[:at] + mutation.new + source[at + len(mutation.old) :]


def covering_tests(
    root: Path,
    module: str,
    changed_tests: Sequence[str],
    limit: int = MAX_TESTS,
    usable: Callable[[str], bool] = lambda _path: True,
) -> list[str]:
    """The test modules that name ``module``: the PR's own first, then those named for it, at most ``limit``.

    A test covers a module when its text holds the module's name as a whole word
    (``widget`` in ``import widget`` or a comment, not in ``widgety``).
    """
    path = PurePosixPath(module)
    stem = path.parent.name if path.stem == "__init__" else path.stem
    pattern = re.compile(rf"\b{re.escape(stem)}\b")
    mentioning = [
        rel
        for rel in sorted(
            p.relative_to(root).as_posix() for p in (root / "tests").rglob("test_*.py")
        )
        if usable(rel)
        and pattern.search((root / rel).read_text(encoding="utf-8", errors="replace"))
    ]
    own = [rel for rel in changed_tests if rel in mentioning]
    named = [
        rel for rel in mentioning if stem in PurePosixPath(rel).name and rel not in own
    ]
    rest = [rel for rel in mentioning if rel not in own and rel not in named]
    return [*own, *named, *rest][:limit]


def limit_mutations(
    entries: Sequence[tuple[str, Mutation]], limit: int
) -> tuple[list[tuple[str, Mutation]], int]:
    """The first ``limit`` entries and how many were left out."""
    kept = list(entries[: max(limit, 0)])
    return kept, len(entries) - len(kept)


def render_mutants_file(
    entries: Sequence[tuple[str, Mutation, Sequence[str]]],
) -> tuple[str, dict[str, tuple[str, Mutation]]]:
    """A mutants file ``mutant_run.py`` reads, and ``{row name: (path, mutation)}``."""
    names: dict[str, tuple[str, Mutation]] = {}
    rows = []
    for number, (path, mutation, tests) in enumerate(entries, start=1):
        name = f"m{number:03d}"
        names[name] = (path, mutation)
        rows.append(
            f"    ({path!r}, {mutation.old!r}, {mutation.new!r}, {name!r}, {list(tests)!r}),\n"
        )
    return "MUTANTS = [\n" + "".join(rows) + "]\n", names


def survivors(output: str, names: Mapping[str, tuple[str, Mutation]]) -> list[Survivor]:
    """The mutants the runner's ``SURVIVED <name>:`` lines name, in the runner's order."""
    return [
        Survivor(names[name][0], names[name][1].line, names[name][1].description)
        for name in _SURVIVED.findall(output)
        if name in names
    ]


def finished_count(output: str, names: Mapping[str, tuple[str, Mutation]]) -> int:
    """How many distinct mutants the runner printed a verdict for."""
    return len({name for name in _VERDICT.findall(output) if name in names})


def summary(
    found: Sequence[Survivor],
    tested: int,
    not_run: int = 0,
    notes: Sequence[str] = (),
    finished: int | None = None,
    gate: bool = False,
) -> str:
    """The job summary, in Markdown. ``finished`` is set when the runner was stopped early."""
    mode = "gate" if gate else "advisory"
    lines = [f"### Changed-line mutation testing ({mode})", ""]
    if finished is not None and finished < tested:
        lines.append(
            f"Stopped at the time limit: {finished} of {tested} mutants finished, {len(found)} of them survived; the other {tested - finished} were not judged."
        )
        lines += ["", *(f"- `{s.path}:{s.line}` {s.description}" for s in found)]
    elif found:
        lines += [
            f"{len(found)} of {tested} mutants of the added lines survived: every covering test passed with the line changed.",
            "A survivor is a line no test pins, or a mutation equal to the original; "
            + (
                "in gate mode it fails this job."
                if gate
                else "it does not fail this job."
            ),
            "",
            *(f"- `{s.path}:{s.line}` {s.description}" for s in found),
        ]
    elif tested == 0:
        lines.append("No mutant of the added lines had a covering test to run.")
    else:
        lines.append(
            f"No mutant survived: {tested} mutants of the added lines were all killed."
        )
    if not_run:
        lines += [
            "",
            f"{not_run} mutants were not run (past the cap, or no Elasticsearch-free test names their module).",
        ]
    lines += ["", *notes]
    return "\n".join(lines).rstrip() + "\n"


def _es_free_filter(root: Path) -> Callable[[str], bool]:
    """Accept only tests the cluster-free lane runs, when this tree has that lane's list."""
    if not (root / "tests" / "es_lane_split.py").is_file():
        return lambda _path: True
    sys.path.insert(0, str(root))
    try:
        from tests.es_lane_split import es_free_run_set  # noqa: PLC0415

        members = es_free_run_set()
    except Exception as error:  # noqa: BLE001  # advisory: an unreadable list runs nothing, and says so
        print(
            f"changed_line_mutants: cannot read the ES-free run set: {error}",
            file=sys.stderr,
        )
        members = frozenset()
    return members.__contains__


def _plan(
    root: Path, base: str, max_mutants: int, dirs: Sequence[str] = SOURCE_DIRS
) -> tuple[list[tuple[str, Mutation, list[str]]], int]:
    """The ``(path, mutation, tests)`` rows to run, and the count of mutants left out."""
    since = added_lines.merge_base(root, base)
    changed_tests = sorted(added_lines.added_lines(root, since, is_test_path))
    pairs: list[tuple[str, Mutation]] = []
    for path, lines in sorted(
        added_lines.added_lines(
            root, since, lambda path: is_mutable_path(path, dirs)
        ).items()
    ):
        if lines:
            try:
                source = (root / path).read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                continue  # advisory: a file that is not UTF-8 is skipped, not a crash
            pairs += [(path, m) for m in mutations(source, lines)]
    usable = _es_free_filter(root)
    tests: dict[str, list[str]] = {}
    runnable: list[tuple[str, Mutation]] = []
    left_out = 0
    for path, mutation in pairs:
        if path not in tests:
            tests[path] = covering_tests(root, path, changed_tests, MAX_TESTS, usable)
        if tests[path]:
            runnable.append((path, mutation))
        else:
            left_out += 1
    kept, capped = limit_mutations(runnable, max_mutants)
    rows = [(path, mutation, tests[path]) for path, mutation in kept]
    return rows, left_out + capped


GRACE_SECS = 60


def _run_runner(
    root: Path, text: str, timeout: int, grace: int = GRACE_SECS
) -> tuple[int, str]:
    """Run ``mutant_run.py``; past ``timeout`` stop it with SIGTERM so it restores the mutated file.

    SIGKILL would leave the mutant on disk and the journal in ``.git``; the kill
    comes only after ``grace`` seconds. The output it had printed is kept.
    """
    with tempfile.TemporaryDirectory(prefix="changed-line-mutants-") as scratch:
        mutants = Path(scratch) / "mutants.py.txt"
        mutants.write_text(text, encoding="utf-8")
        process = subprocess.Popen(  # noqa: S603  # sys.executable runs the sibling mutant_run.py on a file in a scratch directory
            [
                sys.executable,
                str(Path(__file__).resolve().parent / "mutant_run.py"),
                str(mutants),
                "--root",
                str(root),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=root,
        )
        try:
            out, _ = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                out, _ = process.communicate(timeout=grace)
            except subprocess.TimeoutExpired:
                process.kill()
                out, _ = process.communicate()
            return 124, out or ""
    return process.returncode, out or ""


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--base", default="origin/main")
    parser.add_argument(
        "--summary",
        default="",
        help="a file to append the Markdown summary to ($GITHUB_STEP_SUMMARY)",
    )
    parser.add_argument("--max-mutants", type=int, default=MAX_MUTANTS)
    parser.add_argument(
        "--timeout-secs", type=int, default=1500, help="cap on the whole mutant_run.py"
    )
    parser.add_argument(
        "--source-dir",
        action="append",
        dest="source_dirs",
        help="a directory whose added lines are mutated; repeatable (default: scripts, packages)",
    )
    parser.add_argument(
        "--gate",
        action="store_true",
        help="exit 1 on a survivor or on a run that could not judge every planned mutant",
    )
    args = parser.parse_args(argv)
    dirs = tuple(args.source_dirs or SOURCE_DIRS)
    root = Path(args.root).resolve()
    notes: list[str] = []
    found: list[Survivor] = []
    rows: list[tuple[str, Mutation, list[str]]] = []
    not_run = 0
    finished: int | None = None
    try:
        rows, not_run = _plan(root, args.base, args.max_mutants, dirs)
    except (added_lines.DeltaUnreadable, OSError) as error:
        notes.append(f"The added lines could not be read: {error}")
    if rows:
        text, names = render_mutants_file(rows)
        code, output = _run_runner(root, text, args.timeout_secs)
        found = survivors(output, names)
        if code == 124:
            finished = finished_count(output, names)
            notes.append(
                f"`mutant_run.py` ran past {args.timeout_secs}s and was stopped with SIGTERM so it restored the file; the survivors above are those it finished."
            )
        elif code not in (0, 1):
            notes.append(
                f"`mutant_run.py` stopped with exit {code}:\n\n```\n{output[-1500:]}\n```"
            )
        elif code == 1:
            notes.append(
                "`mutant_run.py` exited 1: some mutants errored or were not tested, or a baseline failed. Its output:\n\n```\n"
                + output[-1500:]
                + "\n```"
            )
    report = summary(found, len(rows), not_run, notes, finished, gate=args.gate)
    print(report)
    if args.summary:
        with Path(args.summary).open("a", encoding="utf-8") as handle:
            handle.write(report)
    return 1 if args.gate and (found or notes) else 0


if __name__ == "__main__":
    sys.exit(main())
