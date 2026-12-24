#!/usr/bin/env python3
"""Find the test assertions that pass over an empty iterable, in a sister's tests directory (#15858).

A test that asserts inside a ``for`` loop, or asserts ``all(...)`` over a
generator, judges nothing when the iterable is empty: the loop body never runs
and ``all([])`` is ``True``. The same is true of the collect-then-assert shape,
where a loop appends the offenders to a list and the test ends on
``assert not offenders``. This module is the class-level detector a sister
repository runs from its core checkout (Docs: sister-repo-gates);
the sister's own gate test imports it and holds its ratchet file.

    python3 .prism-core/scripts/census_empty_iterable_asserts.py [--tests-dir <dir>]

prints the counts and every site. ``--tests-dir`` defaults to ``tests`` of the
working directory, the sister's own root: never core's. Standard library only.

SHAPES, over every ``test*`` function in ``<tests-dir>/**/test_*.py``
  A  a ``for`` whose body holds an ``assert``, or ``assert all(<genexp|listcomp>)``
  B  collect-then-assert: a ``for`` whose body appends/adds/extends a bare name
     that a later ``assert not NAME`` / ``assert NAME == []`` then judges
  C  numeric floor, ``assert len(...) >= N`` with N > 1. REPORTED, never
     judged: a floor against a tree that grows can go stale as the tree grows, but
     a floor is also how a test says "at least this many exist", and the
     detector cannot tell the two apart.

A SITE IS NOT A DEFECT when one of these holds, and the detector stops there:
  * the iterable is a non-empty literal, a module-level name bound to one
    (also through ``frozenset``/``set``/``tuple``/``dict``), a name the test
    binds once to one and never mutates, or ``range``/``sorted``/``list``/
    ``tuple``/``enumerate``/``zip``/``.items()``/``.keys()``/``.values()`` over
    such a literal;
  * an EARLIER ``assert`` or ``if ...: raise/pytest.fail`` in the same
    function names an identifier the iterable uses;
  * the iterable comes from a same-module helper (or fixture) that REFUSES an
    empty result: it asserts, or raises under ``if``, on a name that it then
    returns. This is the one level of call graph the first census could not
    follow;
  * the site's own line, or the line above it, carries
    ``NON-EMPTY-BY: <reason>``, written by a reviewer who read the site. The
    reason is required.

WHAT THIS CANNOT SEE, so a clean run is not read as wider than it is.
  * A guard more than one call away, or in a ``conftest.py`` fixture.
  * An ``assert`` in a loop that is nested in an outer loop which is itself
    guarded: the inner loop is judged on its own iterable, as it should be,
    but a guard that covers it through the outer loop is not credited.
  * Loops inside helpers that are not ``test*`` functions are not examined.
  * The identifier-overlap rule credits a guard on an UNRELATED expression
    that happens to share an identifier with the iterable.
  * Shape B sees only ``.append``/``.add``/``.extend`` on a bare name.
  * NEAREST SHAPE NOT CAUGHT: the one-expression forms of B, with no loop
    to find: ``assert not any(<genexp>)``, ``assert not [<listcomp>]`` and
    ``assert [<listcomp>] == []``. All three pass over an empty iterable, and
    all three read as a check that something is absent, which is the reason a
    reviewer skims them.
  * The substring issue-number match (``"12" in "112"``) is a TYPE question
    (``str in str`` against ``x in list`` is the same AST) and stays a review
    question.
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

#: ``NON-EMPTY-BY: <reason>``; the reason is required, so a bare tag does not
#: exempt a site (an undocumented exemption is how a gate quietly narrows).
MARKER = re.compile(r"NON-EMPTY-BY:\s*(\S.*)")

_WRAPPERS = frozenset(
    {"sorted", "list", "tuple", "set", "frozenset", "reversed", "enumerate", "iter"}
)
_MUTATORS = frozenset(
    {"append", "add", "extend", "update", "insert", "remove", "pop", "clear", "discard"}
)


@dataclass(frozen=True)
class Site:
    module: str
    function: str
    shape: str  # "A", "B" or "C"
    lineno: int
    iterable: str

    @property
    def key(self) -> str:
        """The identity the ratchet compares: no line number, so an edit above
        a site does not read as one site fixed and another planted."""
        return f"{self.module}::{self.function}::{self.shape}::{self.iterable}"

    def __str__(self) -> str:
        return f"{self.module}:{self.lineno} [{self.shape}] {self.function}: {self.iterable}"


def _names(node: ast.AST) -> set[str]:
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | {
        n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)
    }


def _is_literal(node: ast.AST, consts: set[str]) -> bool:
    """True when *node* is a collection that is non-empty by construction."""
    if isinstance(node, ast.List | ast.Tuple | ast.Set):
        return bool(node.elts)
    if isinstance(node, ast.Dict):
        return bool(node.keys)
    if isinstance(node, ast.Name):
        return node.id in consts
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if isinstance(func, ast.Name) and func.id in _WRAPPERS | {"zip", "range"}:
        if not node.args:
            return False
        if func.id == "range":
            return all(isinstance(a, ast.Constant) for a in node.args) and any(
                isinstance(a, ast.Constant) and a.value for a in node.args
            )
        if func.id == "zip":
            strict = any(
                k.arg == "strict"
                and isinstance(k.value, ast.Constant)
                and k.value.value
                for k in node.keywords
            )
            parts = [_is_literal(a, consts) for a in node.args]
            return any(parts) if strict else all(parts)
        return _is_literal(node.args[0], consts)
    if isinstance(func, ast.Attribute) and func.attr in ("items", "keys", "values"):
        return _is_literal(func.value, consts)
    return False


def _bound_literal_names(body: list[ast.stmt]) -> set[str]:
    """Names bound once to a non-empty literal in *body* and never mutated."""
    consts: set[str] = set()
    assigned: Counter[str] = Counter()
    for node in ast.walk(ast.Module(body=body, type_ignores=[])):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                for name in ast.walk(target):
                    if isinstance(name, ast.Name):
                        assigned[name.id] += 1
        elif isinstance(node, ast.AnnAssign | ast.AugAssign) and isinstance(
            node.target, ast.Name
        ):
            assigned[node.target.id] += 1
        elif isinstance(node, ast.For | ast.comprehension):
            for name in ast.walk(node.target):
                if isinstance(name, ast.Name):
                    assigned[name.id] += 1
    mutated = {
        n.func.value.id
        for n in ast.walk(ast.Module(body=body, type_ignores=[]))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr in _MUTATORS
        and isinstance(n.func.value, ast.Name)
    }
    changed = True
    while changed:
        changed = False
        for node in ast.walk(ast.Module(body=body, type_ignores=[])):
            if not isinstance(node, ast.Assign | ast.AnnAssign) or node.value is None:
                continue
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if len(targets) != 1 or not isinstance(targets[0], ast.Name):
                continue
            bound = targets[0].id
            if bound in consts or assigned[bound] != 1 or bound in mutated:
                continue
            value = node.value
            if (
                isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id in {"frozenset", "set", "tuple", "dict", "list"}
                and value.args
            ):
                value = value.args[0]
            if _is_literal(value, consts):
                consts.add(bound)
                changed = True
    return consts


def _returns_names(fn: ast.FunctionDef) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Return | ast.Yield | ast.YieldFrom) and node.value:
            found |= _names(node.value)
    return found


def _is_fail_call(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and "fail" in ast.unparse(node.value.func)
    )


def _emptiness_names(test: ast.AST) -> set[str]:
    """Names that *test* judges for emptiness, and only those.

    ``found``, ``not found``, ``len(found) ...`` and ``found == []`` count.
    ``isinstance(found, dict)`` and ``found["k"] == 3`` name the identifier and
    say nothing about whether *found* is empty, so they do not.
    """
    if isinstance(test, ast.Name):
        return {test.id}
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        return _emptiness_names(test.operand)
    if isinstance(test, ast.BoolOp):
        return set().union(*(_emptiness_names(v) for v in test.values))
    if isinstance(test, ast.Compare):
        sides = [test.left, *test.comparators]
        found: set[str] = set()
        for side in sides:
            if (
                isinstance(side, ast.Call)
                and isinstance(side.func, ast.Name)
                and side.func.id == "len"
                and side.args
                and isinstance(side.args[0], ast.Name)
            ):
                found.add(side.args[0].id)
        empty = (ast.List, ast.Dict, ast.Set, ast.Tuple)
        if any(
            isinstance(s, empty) and not getattr(s, "elts", getattr(s, "keys", 1))
            for s in sides
        ):
            found |= {s.id for s in sides if isinstance(s, ast.Name)}
        return found
    return set()


def _guard_test(node: ast.AST) -> ast.expr | None:
    """The test of an ``assert``, or of an ``if`` whose body raises or fails; else None."""
    if isinstance(node, ast.Assert):
        return node.test
    if isinstance(node, ast.If) and any(
        isinstance(s, ast.Raise) or _is_fail_call(s) for s in node.body
    ):
        return node.test
    return None


@dataclass(frozen=True)
class _Scope:
    """What one test function shows non-empty: its literals, guards, parameters,
    the calls each local name was bound from, and the module's refusing helpers."""

    consts: set[str]
    guards: list[tuple[int, set[str]]]
    params: set[str]
    local_calls: dict[str, set[str]]
    refusing: set[str]

    def refused(self, it: ast.AST) -> bool:
        """The iterable comes from a helper or fixture that refuses empty."""
        called = {
            c.func.id
            for c in ast.walk(it)
            if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
        }
        for name in (n.id for n in ast.walk(it) if isinstance(n, ast.Name)):
            called |= self.local_calls.get(name, set())
            if name in self.params:
                called.add(name)
        return bool(called & self.refusing)

    def covered(self, it: ast.AST, line: int) -> bool:
        if _is_literal(it, self.consts) or self.refused(it):
            return True
        used = _names(it)
        return any(g_line < line and used & g_names for g_line, g_names in self.guards)


def _refusing_helpers(tree: ast.Module) -> set[str]:
    """Module-level functions that refuse an empty result.

    A function refuses when it asserts, or raises under an ``if``, on the
    EMPTINESS of a name that it returns or yields: ``assert found`` does,
    ``assert isinstance(found, dict)`` does not.
    """
    refusing: set[str] = set()
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        returned = _returns_names(fn)
        if not returned:
            continue
        for node in ast.walk(fn):
            test = _guard_test(node)
            if test is not None and _emptiness_names(test) & returned:
                refusing.add(fn.name)
                break
    return refusing


def _guards(fn: ast.FunctionDef) -> list[tuple[int, set[str]]]:
    found: list[tuple[int, set[str]]] = []
    for node in ast.walk(fn):
        test = _guard_test(node)
        if test is not None and isinstance(node, ast.stmt):
            found.append((node.lineno, _names(test)))
    return found


def _empty_asserts(fn: ast.FunctionDef) -> list[tuple[int, str]]:
    """``(lineno, NAME)`` for each ``assert not NAME`` / ``assert NAME == []``."""
    found: list[tuple[int, str]] = []
    for node in ast.walk(fn):
        if not isinstance(node, ast.Assert):
            continue
        test = node.test
        if (
            isinstance(test, ast.UnaryOp)
            and isinstance(test.op, ast.Not)
            and isinstance(test.operand, ast.Name)
        ):
            found.append((node.lineno, test.operand.id))
        elif (
            isinstance(test, ast.Compare)
            and isinstance(test.left, ast.Name)
            and isinstance(test.ops[0], ast.Eq)
            and isinstance(test.comparators[0], ast.List | ast.Dict | ast.Set)
            and not (
                getattr(test.comparators[0], "elts", None)
                or getattr(test.comparators[0], "keys", None)
            )
        ):
            found.append((node.lineno, test.left.id))
    return found


def _marked(lines: list[str], lineno: int) -> bool:
    for n in (lineno, lineno - 1):
        if 1 <= n <= len(lines) and MARKER.search(lines[n - 1]):
            return True
    return False


def find_sites(source: str, module: str) -> list[Site]:
    """Shapes A, B and C in *source*, for the module named *module*."""
    tree = ast.parse(source)
    lines = source.splitlines()
    module_consts = _bound_literal_names(tree.body)
    refusing = _refusing_helpers(tree)
    sites: dict[tuple[int, str], Site] = {}

    def add(fn: ast.FunctionDef, shape: str, lineno: int, expr: ast.AST) -> None:
        text = " ".join(ast.unparse(expr).split())
        sites.setdefault((lineno, shape), Site(module, fn.name, shape, lineno, text))

    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef) or not fn.name.startswith("test"):
            continue
        consts = module_consts | _bound_literal_names(fn.body)
        guards = _guards(fn)
        params = {a.arg for a in fn.args.args + fn.args.kwonlyargs}
        local_calls: dict[str, set[str]] = {}
        for node in ast.walk(fn):
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target = node.targets[0]
                if isinstance(target, ast.Name):
                    local_calls.setdefault(target.id, set()).update(
                        c.func.id
                        for c in ast.walk(node.value)
                        if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
                    )
        covered = _Scope(consts, guards, params, local_calls, refusing).covered

        empties = _empty_asserts(fn)
        for node in ast.walk(fn):
            if isinstance(node, ast.For):
                if covered(node.iter, node.lineno) or _marked(lines, node.lineno):
                    continue
                if any(
                    isinstance(n, ast.Assert) for s in node.body for n in ast.walk(s)
                ):
                    add(fn, "A", node.lineno, node.iter)
                    continue
                targets = {
                    c.func.value.id
                    for s in node.body
                    for c in ast.walk(s)
                    if isinstance(c, ast.Call)
                    and isinstance(c.func, ast.Attribute)
                    and c.func.attr in ("append", "add", "extend")
                    and isinstance(c.func.value, ast.Name)
                }
                if any(
                    line > node.lineno and name in targets for line, name in empties
                ):
                    add(fn, "B", node.lineno, node.iter)
            elif (
                isinstance(node, ast.Assert)
                and isinstance(node.test, ast.Call)
                and isinstance(node.test.func, ast.Name)
                and node.test.func.id == "all"
                and node.test.args
                and isinstance(node.test.args[0], ast.GeneratorExp | ast.ListComp)
            ):
                it = node.test.args[0].generators[0].iter
                if not covered(it, node.lineno) and not _marked(lines, node.lineno):
                    add(fn, "A", node.lineno, it)
            if (
                isinstance(node, ast.Assert)
                and isinstance(node.test, ast.Compare)
                and isinstance(node.test.left, ast.Call)
                and isinstance(node.test.left.func, ast.Name)
                and node.test.left.func.id == "len"
                and isinstance(node.test.ops[0], ast.GtE | ast.Gt)
                and isinstance(node.test.comparators[0], ast.Constant)
                and isinstance(node.test.comparators[0].value, int)
                and node.test.comparators[0].value > 1
            ):
                add(fn, "C", node.lineno, node.test)
    return sorted(sites.values(), key=lambda s: (s.lineno, s.shape))


def census(tests_dir: Path) -> list[Site]:
    """Every site in ``<tests_dir>/**/test_*.py``, judged shapes (A, B) and C."""
    found: list[Site] = []
    for path in sorted(tests_dir.rglob("test_*.py")):
        found += find_sites(path.read_text(encoding="utf-8"), path.name)
    return found


def judged(sites: list[Site]) -> list[Site]:
    """The sites the gate holds: A and B. C is reported, never judged."""
    return [s for s in sites if s.shape in ("A", "B")]


def read_baseline(text: str) -> Counter[str]:
    """The ratchet file: one site key per line, ``#`` starts a comment."""
    return Counter(
        line for line in map(str.strip, text.splitlines()) if line and line[0] != "#"
    )


def ratchet(sites: list[Site], baseline: Counter[str]) -> tuple[list[str], list[str]]:
    """``(new, stale)`` keys: judged sites the baseline lacks, and baseline keys no site has.

    Compared as multisets of keys, not as counts, so planting one vacuous
    assert while fixing another does not net to zero; and a stale key is a
    failure, so the baseline can only shrink.
    """
    current = Counter(s.key for s in judged(sites))
    return sorted((current - baseline).elements()), sorted(
        (baseline - current).elements()
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--tests-dir",
        type=Path,
        default=Path("tests"),
        help="the sister's tests directory (default: tests of the working directory)",
    )
    args = parser.parse_args(argv)
    if not args.tests_dir.is_dir():
        print(
            f"census_empty_iterable_asserts: no tests directory at {args.tests_dir}; "
            "run it from the sister's root or pass --tests-dir <dir>",
            file=sys.stderr,
        )
        return 2
    sites = census(args.tests_dir)
    for shape in "ABC":
        mine = [s for s in sites if s.shape == shape]
        print(
            f"shape {shape}: {len(mine)} sites in {len({s.module for s in mine})} modules"
        )
    for site in sites:
        print(site)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
