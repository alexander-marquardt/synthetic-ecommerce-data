#!/usr/bin/env python3
"""Fail a pull request when a test lets a mutant of its added lines live (#1181).

    uv run python scripts/changed_line_mutants_gate.py --base BASE [--head HEAD] [--pr PR]

The required ``mutants`` job. The pinned copy of core's ``changed_line_mutants.py``
(``.github/pr-checks/``) plans small defects on the Python lines the change adds under
``scripts/`` and ``src/``; the vendored ``mutant_run.py`` plants them one at a time and runs the
test files that name the module. It exits 1 on a mutant those tests let live, on tests that fail
with nothing planted, and on a runner that crashed. Everything it did not judge is printed and
fails nothing. A mutant no test can notice takes a line in the pull request's body,
``Mutant-Survivor: <id> - <reason>``. Docs: docs/type-and-mutant-gates.md.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

REPO = Path(__file__).resolve().parents[1]
COPY = REPO / ".github" / "pr-checks" / "scripts"
RUNNER = REPO / "vendor" / "prism" / "scripts" / "mutant_run.py"
sys.path = [str(REPO / "scripts"), str(COPY), *sys.path]

import ci_shared_builds  # noqa: E402

planner = importlib.import_module("changed_line_mutants")

DIRS = ("scripts", "src")
#: The planned seconds of one run, and what one mutant's tests may take of them.
BUDGET_SECS = 600.0
SET_SECS = 60.0
#: What a pytest start costs, and a test file scripts/ci_shard_weights.json does not list yet.
START_SECS = 3.0
UNWEIGHED_SECS = 5.0
#: The wall clock past which the runner is stopped, and what it then has to restore the file.
CAP_SECS = 1200.0
GRACE_SECS = 60.0
#: The number and sign mutants, left out of the :data:`DRAWINGS`.
COORDINATES = re.compile(r"`(?:[+-]|\d\w*)` -> ")
#: Every drawing file under src/, as ``Path.match`` patterns, but the :data:`JUDGED_KITS`: a
#: drawing is coordinates, and no test holds each of them. A module that also holds prices, counts,
#: rows or rules is no drawing.
DRAWINGS = (
    "kit_*.py",
    "*_brand_styles.py",
    "domains/retail/kit.py",
    "domains/retail/appliance_finish.py",
    "domains/retail/bag_light.py",
    "domains/retail/barry_plotter_emblems.py",
    "domains/retail/costume_light.py",
    "domains/retail/film_emblems.py",
    "domains/retail/house_marks.py",
    "domains/retail/jewellery_light.py",
    "domains/retail/paper_light.py",
    "domains/retail/wood_finish.py",
    "domains/retail/sewing_light.py",
    "domains/industrial/drawing/brand_marks.py",
    "domains/industrial/drawing/breadth_hardware.py",
    "domains/industrial/drawing/breadth_light.py",
    "domains/industrial/drawing/breadth_products.py",
    "domains/industrial/drawing/breadth_shapes.py",
    "domains/industrial/drawing/breadth_shop.py",
    "domains/industrial/drawing/case_figures.py",
    "domains/industrial/drawing/figures.py",
    "domains/industrial/drawing/hammer_figures.py",
    "domains/industrial/drawing/hanger_figures.py",
    "domains/industrial/drawing/headless.py",
    "domains/industrial/drawing/lit.py",
    "domains/industrial/drawing/plain_screw.py",
    "domains/industrial/drawing/primitives.py",
)
#: The kits the ``kit_*.py`` pattern matches that are no drawing: each caps, defaults, limits or
#: branches on how many items a pack or set holds or shows, or reads a pack size as a count, weight
#: or volume, or is a type's row. A kit stays a drawing when it draws exactly the record's count
#: (``kit_plain_goods.py``), the same items every time, or only the parts of a single item (a fan's
#: blades, a roll's plies).
JUDGED_KITS = (
    "domains/industrial/product_types/hand_tools/kit_assortment.py",
    "domains/retail/kit_accessories.py",
    "domains/retail/kit_beer.py",
    "domains/retail/kit_books.py",
    "domains/retail/kit_bread.py",
    "domains/retail/kit_carrot.py",
    "domains/retail/kit_chocolate.py",
    "domains/retail/kit_cleaning.py",
    "domains/retail/kit_cups.py",
    "domains/retail/kit_dairy.py",
    "domains/retail/kit_drills.py",
    "domains/retail/kit_drinks.py",
    "domains/retail/kit_flowers.py",
    "domains/retail/kit_furniture.py",
    "domains/retail/kit_health_care.py",
    "domains/retail/kit_home.py",
    "domains/retail/kit_household.py",
    "domains/retail/kit_jewellery.py",
    "domains/retail/kit_lowerbody.py",
    "domains/retail/kit_luggage.py",
    "domains/retail/kit_more.py",
    "domains/retail/kit_office.py",
    "domains/retail/kit_outdoor.py",
    "domains/retail/kit_outdoor_winter.py",
    "domains/retail/kit_pile_look.py",
    "domains/retail/kit_produce.py",
    "domains/retail/kit_seating.py",
    "domains/retail/kit_sewing_notions.py",
    "domains/retail/kit_soft_drinks.py",
    "domains/retail/kit_sports.py",
    "domains/retail/kit_sports_lit.py",
    "domains/retail/kit_suit_sets.py",
    "domains/retail/kit_tableware.py",
    "domains/retail/kit_toy_parts.py",
    "domains/retail/kit_toys.py",
    "domains/retail/kit_toys_craft.py",
)
VERDICT = re.compile(r"^(KILLED|SURVIVED|ERROR|NOT-TESTED|REFUSED)\s+(\S+?):", re.M)
BASELINE_RED = re.compile(r"^BASELINE FAILED:", re.M)
WAIVER = re.compile(r"^Mutant-Survivor:[ \t]*`?([0-9a-f]{8})`?[ \t]+-[ \t]+[^\s<]", re.M)


@dataclass
class Mutant:
    """One planned mutant; ``left_out`` counts the covering tests its run leaves out."""

    path: str
    source: str
    mutation: Any
    tests: tuple[str, ...]
    left_out: int

    @property
    def ident(self) -> str:
        """The same wherever the line moves to, so a waiver outlives a rebase."""
        key = "\n".join((self.path, self.source, self.mutation.description))
        return hashlib.sha256(key.encode()).hexdigest()[:8]

    @property
    def place(self) -> str:
        return f"{self.path}:{self.mutation.line} {self.mutation.description} in `{self.source}`"


def start_of_the_change(root: Path, base: str, head: str) -> str:
    """The commit the added lines are read against.

    On a merge of ``head`` with another commit (the ref GitHub tests) that is the other commit:
    main's tip, which may be ahead of the ``base`` the event named.
    """
    log = ["git", "-C", str(root), "rev-list", "--parents", "-n1", "HEAD"]
    parents = subprocess.check_output(log, text=True).split()[1:]
    others = [parent for parent in parents if parent != head]
    return others[0] if head in parents and others else base


def is_drawing(path: str) -> bool:
    """Whether the repository path is a module under src/ that :data:`DRAWINGS` names and
    :data:`JUDGED_KITS` does not."""
    module = PurePosixPath(path)
    if not path.startswith("src/") or any(module.match(one) for one in JUDGED_KITS):
        return False
    return any(module.match(one) for one in DRAWINGS)


def affordable(
    root: Path, named: list[str], weights: dict[str, float]
) -> tuple[tuple[str, ...], float]:
    """The tests a mutant runs, in order, and their seconds: no shared build, at most SET_SECS."""
    tests, secs = [], START_SECS
    for test in named:
        cost = weights.get(test, UNWEIGHED_SECS)
        if secs + cost <= SET_SECS and not ci_shared_builds.reads_a_build(test, root):
            tests.append(test)
            secs += cost
    return tuple(tests), secs


def plan(root: Path, base: str, budget: float) -> tuple[list[Mutant], list[str], dict[str, int]]:
    """The mutants to run, one line for each file whose mutants are not all run, and by file how
    many mutants :data:`COORDINATES` leaves out of a drawing."""
    since = planner.added_lines.merge_base(root, base)
    added = planner.added_lines.added_lines
    own = sorted(added(root, since, planner.is_test_path))
    table = root / "scripts" / "ci_shard_weights.json"
    weights = json.loads(table.read_text(encoding="utf-8")) if table.is_file() else {}
    mutants: list[Mutant] = []
    not_run: list[str] = []
    coordinates: dict[str, int] = {}
    left = budget
    changed = added(root, since, lambda path: planner.is_mutable_path(path, DIRS))
    for path, lines in sorted(changed.items()):
        if not lines:
            continue
        text = (root / path).read_bytes().decode("utf-8")
        planned = planner.mutations(text, lines)
        drawing = is_drawing(path)
        found = [m for m in planned if not (drawing and COORDINATES.match(m.description))]
        if len(found) < len(planned):
            coordinates[path] = len(planned) - len(found)
        if not found:
            continue
        named = planner.covering_tests(root, path, own, sys.maxsize)
        tests, secs = affordable(root, named, weights)
        if not tests:
            why = f"no test that runs here names it ({len(named)} left out)"
            not_run.append(f"NOT RUN {path}: {len(found)} mutants, {why}")
            continue
        runs = min(len(found) + 1, int(left / secs))  # one of them is the baseline's
        fit = max(runs - 1, 0)
        if fit:
            left -= secs * runs
        for mutation in found[:fit]:
            source = text.splitlines()[mutation.line - 1].strip()
            mutants.append(Mutant(path, source, mutation, tests, len(named) - len(tests)))
        if fit < len(found):
            over = f"past the {budget:.0f} s budget"
            not_run.append(f"NOT RUN {path}: {len(found) - fit} mutants, {over}")
    return mutants, not_run, coordinates


def run_file(root: Path, mutants: list[Mutant], secs: float) -> tuple[dict[str, str], str]:
    """Each judged mutant's verdict by row name, and why the run failed ("" when it did not)."""
    text, _ = planner.render_mutants_file([(m.path, m.mutation, m.tests) for m in mutants])
    with tempfile.TemporaryDirectory(prefix="mutants-") as scratch:
        listed = Path(scratch) / "mutants.py.txt"
        listed.write_text(text, encoding="utf-8")
        command = [sys.executable, str(RUNNER), str(listed), "--root", str(root)]
        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=root
        )
        stopped = False
        try:
            out, _ = process.communicate(timeout=secs)
        except subprocess.TimeoutExpired:
            stopped = True
            process.terminate()  # never SIGKILL first: the runner restores the mutated file
            try:
                out, _ = process.communicate(timeout=GRACE_SECS)
            except subprocess.TimeoutExpired:
                process.kill()
                out, _ = process.communicate()
    verdicts = {name: verdict for verdict, name in VERDICT.findall(out)}
    if BASELINE_RED.search(out):
        return verdicts, f"its tests fail with no mutant planted:\n{out}"
    if not stopped and process.returncode not in (0, 1):
        return verdicts, f"the runner stopped with exit {process.returncode}:\n{out}"
    return verdicts, ""


def waivers(pr: str) -> set[str]:
    """The ids the pull request's body, as it is now, gives a reason for."""
    if not pr:
        return set()
    done = subprocess.run(
        ["gh", "pr", "view", pr, "--json", "body", "--jq", ".body"],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        print(f"mutants: could not read the body of {pr}: {done.stderr.strip()}")
        return set()
    return set(WAIVER.findall(done.stdout))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="the pull request's base commit")
    parser.add_argument("--head", default="", help="the pull request's head commit")
    parser.add_argument("--pr", default="", help="the pull request, to read its body")
    parser.add_argument("--root", type=Path, default=REPO)
    parser.add_argument("--budget", type=float, default=BUDGET_SECS, help="planned seconds")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    base = start_of_the_change(root, args.base, args.head)
    mutants, not_run, coordinates = plan(root, base, args.budget)
    deadline = time.monotonic() + CAP_SECS
    failed: list[str] = []
    survived: list[Mutant] = []
    killed = 0
    for path in dict.fromkeys(m.path for m in mutants):
        of_file = [m for m in mutants if m.path == path]
        verdicts, why = run_file(root, of_file, deadline - time.monotonic())
        if why:
            failed.append(f"FAILED {path}: {why}")
        for number, mutant in enumerate(of_file, start=1):
            verdict = verdicts.get(f"m{number:03d}", "not reached")
            if verdict == "KILLED":
                killed += 1
            elif verdict == "SURVIVED":
                survived.append(mutant)
            else:
                not_run.append(f"NOT JUDGED {mutant.place}: {verdict}")
    waived = waivers(args.pr) if survived else set()
    held: list[Mutant] = []
    for mutant in survived:
        if mutant.left_out:
            print(f"LISTED {mutant.place}: survived; {mutant.left_out} covering test files not run")
        elif mutant.ident in waived:
            print(f"WAIVED {mutant.ident} {mutant.place}")
        else:
            held.append(mutant)
            print(f"SURVIVED {mutant.ident} {mutant.place}")
    left_out = [f"LEFT OUT {p}: {n} number and sign mutants" for p, n in coordinates.items()]
    print("\n".join([*left_out, *not_run, *failed]))
    if held:
        print(
            "Make a test fail on each SURVIVED mutant (docs/type-and-mutant-gates.md). One no test"
            " can notice takes a line in the pull request's body, then a re-run of this job:\n"
            "  Mutant-Survivor: <id> - <reason>"
        )
    word = "FAIL" if held or failed else "PASS"
    print(
        f"mutants: {word}: {len(mutants)} run, {killed} killed, {len(survived)} survived,"
        f" {sum(coordinates.values())} left out"
    )
    return 1 if held or failed else 0


if __name__ == "__main__":
    sys.exit(main())
