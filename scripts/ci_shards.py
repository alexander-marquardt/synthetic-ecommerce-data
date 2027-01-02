#!/usr/bin/env python3
"""Which test files one shard of the CI ``tests`` job runs (#348).

    ci_shards.py --shard K --of N     # the files of shard K (1..N), one per line
    ci_shards.py --shard all          # every test file, for a run that is not sharded
    ci_shards.py --shard K --of N --base B --head H   # the same, for the files B..H reaches (#495)
    ci_shards.py --plan K --of N --base B --head H    # ``shards=<n>`` then shard K's files
    ci_shards.py --refresh JUNIT...   # rewrite scripts/ci_shard_weights.json from junit reports
    ci_shards.py --workers FILE...    # the worker count for a shard running these files (#790)
    ci_shards.py --refresh-peaks PEAKS_JSON...   # rewrite scripts/ci_module_peaks.json
    ci_shards.py --refresh-residue RESIDUE_JSON...   # rewrite scripts/ci_module_residue.json

The workflow's ``tests`` job is a matrix of N shards on GitHub-hosted runners, each running
``pytest -n auto --dist loadgroup`` over the files this prints. The suite is about 27
minutes of work on one core and merges are serial, so how fast a merge lands is how fast
the slowest shard ends (``gen-merge-minutes``: docs/ci-sharding.md).

Every test file lands in exactly one shard, by construction: the files pytest collects
(``test_*.py`` and ``*_test.py`` under ``TEST_DIRS``, which is ``tests/``) are dealt out by the
longest-first rule,
each to the shard with the least work so far, ties to the lower shard. A file's work is its
measured seconds in ``scripts/ci_shard_weights.json``; a file with no entry (a new one)
weighs ``DEFAULT_SECONDS``, so adding a test file never means editing the weights, and the
weights only go stale slowly. ``tests/test_ci_shards_348.py`` checks that every file is in
exactly one shard, that the workflow's matrix is the shard count, and that the shards stay
balanced by the weights.

No shard holds modules that can run at the same time and whose recorded peaks
(``scripts/ci_module_peaks.json``) add up to more than its container less a margin
(``SHARD_PEAK_MB``): the deal keeps them apart, a scoped run takes another shard when it must,
and a plan that cannot fails here with the modules named, not in pytest with an OOM-killed
worker (#1230).

A shard gets three workers only when three whole workers fit too, each with what its earlier
modules left resident (``scripts/ci_module_residue.json``, ``three_workers_mb``, #1318).

``--plan`` prints the files in run order (``run_order``): heaviest first, the files whose
tests xdist spreads last (``--dist loadgroup`` hands a free worker the next module in that
order, so an alphabetical list left a late-sorting heavy module as the tail of the run).
``--shard`` stays alphabetical.
"""

from __future__ import annotations

import argparse
import functools
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WEIGHTS = REPO / "scripts" / "ci_shard_weights.json"
#: Seconds of work assumed for a test file with no measured weight.
DEFAULT_SECONDS = 20.0
#: Seconds of work (the weights') no planned shard may hold: a full run's shard is about 1121 s
#: and takes up to 0.99 s of wall clock per second of weight on a hosted runner, against the
#: job's ``timeout-minutes: 25`` (#704).
SHARD_BUDGET_SECONDS = 1200.0
#: Seconds of work (the weights') one shard of a change-scoped run takes on, the budget: a
#: smaller selection runs on fewer shards, so a pull request does not pay sixteen jobs' set-up
#: for a handful of files (#495), but never on a shard heavier than a full run's (#704).
SCOPED_SHARD_SECONDS = SHARD_BUDGET_SECONDS
#: Files too heavy for one shard: listed in every shard, their test ids dealt out by
#: ``keeps`` (tests/ci_shard_split.py).
SPLIT_FILES: frozenset[str] = frozenset(
    {"tests/test_merge_pr.py", "tests/test_merge_pr_github_ci_348.py"}
)


def keeps(index: int, shard: int, count: int) -> bool:
    """Whether the split file's test at position ``index`` runs in shard ``shard`` (1..count)."""
    return index % count == shard - 1


#: The directories pytest collects: ``testpaths`` of ``pyproject.toml``, which
#: ``tests/test_test_files_collected_362.py`` holds equal to this and to the tracked test files.
TEST_DIRS: tuple[str, ...] = ("tests",)


def collected_test_files(root: Path = REPO) -> list[str]:
    """Every test file pytest collects, as repo-relative posix paths, sorted."""
    found = {
        p
        for directory in TEST_DIRS
        for pattern in ("test_*.py", "*_test.py")
        for p in (root / directory).rglob(pattern)
    }
    return sorted(p.relative_to(root).as_posix() for p in found)


def load_weights(path: Path = WEIGHTS) -> dict[str, float]:
    if not path.exists():
        return {}
    return {name: float(seconds) for name, seconds in json.loads(path.read_text()).items()}


#: Each test module's peak resident memory on a CI worker, in MB (#790): ``--refresh-peaks``
#: writes it from the shards' ``module-peaks-*`` artifacts, and ``--workers`` reads it.
MODULE_PEAKS = REPO / "scripts" / "ci_module_peaks.json"
#: A module over this many MB is heavy: ``HEAVY_MB`` of ``tests/worker_peak.py``, the figure its
#: ``module peak memory:`` line names a module by.
HEAVY_MB = 1500
#: The workers of a shard with no heavy module, when three whole workers fit its container
#: (``three_workers_mb``, #1318).
LIGHT_WORKERS = 3
#: A self-hosted shard's container, in MB: its cgroup's ``memory.max``.
CONTAINER_MB = 6144
#: What a shard's container holds next to the modules on its workers, in MB: about 360 for the
#: runner and pytest's controller, and git's cap of about 800 (docs/ci-sharding.md, #1230).
MARGIN_MB = 1200
#: The most MB the modules that run at the same time in one shard may peak at together.
SHARD_PEAK_MB = CONTAINER_MB - MARGIN_MB
#: The workers of a shard that holds a heavy module: a self-hosted container's cap. A shard with
#: none gets ``LIGHT_WORKERS`` while ``three_workers_mb`` is in the bound (``workers``).
HEAVY_WORKERS = 2
#: The peak assumed for a module the table has no figure for: just heavy, as ``workers`` counts it.
UNMEASURED_MB = HEAVY_MB + 1
#: The runner's cap on ``-n auto``: a self-hosted container sets it, a hosted runner does not.
WORKERS_ENV = "PYTEST_XDIST_AUTO_NUM_WORKERS"


def load_peaks(path: Path = MODULE_PEAKS) -> dict[str, int]:
    if not path.exists():
        return {}
    return {name: int(mb) for name, mb in json.loads(path.read_text(encoding="utf-8")).items()}


#: What each test module leaves resident on its CI worker, in MB (#1318): what a worker grows by
#: over a shard, past any one module's peak. ``--refresh-residue`` writes it from the shards'
#: ``module-residue-*`` artifacts, which ``tests/worker_peak.py`` writes.
MODULE_RESIDUE = REPO / "scripts" / "ci_module_residue.json"


def three_workers_mb(
    files: Sequence[str], peaks: dict[str, int], residue: dict[str, int], spread: frozenset[str]
) -> int:
    """The most MB ``LIGHT_WORKERS`` whole workers can hold over a session of ``files`` (#1318).

    A worker keeps what its earlier modules left, so together the workers hold every module's
    residue, and on top the three running modules hold what each needs past its own residue (its
    recorded peak less that). A module with no recorded residue counts its whole peak, the most it
    can leave; one with no recorded peak counts ``UNMEASURED_MB``. A spread file runs on every
    worker, so it counts on each. Where the figures hold, the estimate is high: a recorded peak
    already has in it the leftovers of the modules that ran before it on its worker.
    """
    kept = 0
    extra: list[int] = []
    for name in files:
        peak = peaks.get(name, UNMEASURED_MB)
        left = residue.get(name, peak)
        copies = LIGHT_WORKERS if name in spread else 1
        kept += left * copies
        extra += [max(peak - left, 0)] * copies
    return kept + sum(sorted(extra, reverse=True)[:LIGHT_WORKERS])


def workers(
    files: list[str],
    peaks: dict[str, int],
    cap: str | None,
    residue: dict[str, int] | None = None,
    spread: frozenset[str] | None = None,
) -> tuple[int | None, str]:
    """The worker count for a shard that runs ``files``, or None to keep the runner's, and why.

    A runner that caps ``-n auto`` below ``LIGHT_WORKERS`` (a 6 GB container's two) gets
    ``LIGHT_WORKERS`` when every file's recorded peak is at most ``HEAVY_MB`` and three whole
    workers fit the container less its margin (``three_workers_mb``, #1318). A file with no
    recorded peak (a new module) counts as heavy. A runner with no cap, or a higher one, keeps it.
    """
    if not cap or not cap.isdigit() or int(cap) >= LIGHT_WORKERS:
        return None, f"workers: the runner's ({WORKERS_ENV}={cap or 'unset'})"
    heavy = [name for name in files if peaks.get(name, HEAVY_MB + 1) > HEAVY_MB]
    if heavy:
        named = ", ".join(
            f"{name} {peaks[name]} MB" if name in peaks else f"{name} not measured"
            for name in heavy
        )
        return None, f"workers: the runner's {cap}, over {HEAVY_MB} MB or not measured: {named}"
    residue = load_peaks(MODULE_RESIDUE) if residue is None else residue
    spread = spread_files(files) if spread is None else spread
    total = three_workers_mb(files, peaks, residue, spread)
    unknown = sum(name not in residue for name in files)
    counted = (
        f"{LIGHT_WORKERS} whole workers can hold {total} MB with what {len(files)} modules leave "
        f"({MODULE_RESIDUE.name}; {unknown} with no figure, counted at their peak)"
    )
    if total > SHARD_PEAK_MB:
        return None, f"workers: the runner's {cap}: {counted}, over {SHARD_PEAK_MB} MB"
    return LIGHT_WORKERS, (
        f"workers: {LIGHT_WORKERS}, not the runner's {cap}: no module of this shard's plan "
        f"measured over {HEAVY_MB} MB ({MODULE_PEAKS.name}), and {counted}, within "
        f"{SHARD_PEAK_MB} MB"
    )


def refresh_peaks(reports: list[Path]) -> dict[str, int]:
    """The peak table from the shards' module-peak files: each module's highest figure of its own.

    A file is one shard's ``{module: MB}``, which ``tests/worker_peak.py`` writes. A worker resets
    its high-water mark before each module but keeps what is resident, so a module that runs
    after a heavier one on the same worker can read over ``HEAVY_MB`` on that one's leftovers. A
    figure over ``HEAVY_MB`` and below its shard's highest is not counted. A figure at or under
    ``HEAVY_MB`` always is, since leftovers only add. A module with no counted figure is left
    out, and ``workers`` counts a module left out as heavy.
    """
    table: dict[str, int] = {}
    for report in reports:
        figures = {name: int(mb) for name, mb in json.loads(report.read_text("utf-8")).items()}
        top = max(figures.values(), default=0)
        for name, mb in figures.items():
            if mb <= HEAVY_MB or mb == top:
                table[name] = max(table.get(name, 0), mb)
    return dict(sorted(table.items()))


def refresh_residue(reports: list[Path]) -> dict[str, int]:
    """The residue table from the shards' module-residue files: each module's highest figure.

    A file is one session's ``{module: MB}``. A figure is what the module left on its own worker, so
    unlike a peak no earlier module's leftovers are in it, and every figure counts.
    """
    table: dict[str, int] = {}
    for report in reports:
        for name, mb in json.loads(report.read_text("utf-8")).items():
            table[name] = max(table.get(name, 0), int(mb))
    return dict(sorted(table.items()))


_SPREAD = re.compile(r"^XDIST_SPREAD\s*=\s*True\b", re.MULTILINE)


def spread_files(files: list[str], root: Path = REPO) -> frozenset[str]:
    """The files whose tests xdist spreads over the workers: a module that sets
    ``XDIST_SPREAD = True`` (tests/xdist_groups.py) and the ``SPLIT_FILES``."""
    spread = set(SPLIT_FILES & set(files))
    for name in files:
        try:
            text = (root / name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if _SPREAD.search(text):
            spread.add(name)
    return frozenset(spread)


def run_order(
    files: list[str], weights: dict[str, float], spread: frozenset[str] | None = None
) -> list[str]:
    """The order pytest is given the files in: heaviest first, ties by name, spread files last.

    ``--dist loadgroup`` gives a free worker the next module in collection order, so a heavy
    module listed late starts when the others are nearly done and is the tail of the run.
    Longest-first closes the gap; a spread file is many small units, so it goes last as the
    filler that levels the workers' ends. Every file is listed once.
    """
    spread = SPLIT_FILES if spread is None else spread
    whole = [name for name in files if name not in spread]
    spreading = [name for name in files if name in spread]
    whole.sort(key=lambda name: (-weights.get(name, DEFAULT_SECONDS), name))
    return whole + sorted(spreading)


class PlanError(ValueError):
    """No deal to this many shards keeps every shard's modules inside its container."""


def concurrent_peak(
    files: list[str], peaks: dict[str, int], spread: frozenset[str]
) -> tuple[int, list[str]]:
    """The most MB the modules of one shard can hold at the same time, and those modules.

    Each of the ``HEAVY_WORKERS`` workers runs one module at a time and any two can meet, so it is
    the sum of the highest peaks. A spread file's tests run on every worker, so it counts on each.
    """
    running = [
        (peaks.get(name, UNMEASURED_MB), name)
        for name in files
        for _ in range(HEAVY_WORKERS if name in spread else 1)
    ]
    top = sorted(running, key=lambda peak: (-peak[0], peak[1]))[:HEAVY_WORKERS]
    return sum(mb for mb, _ in top), [name for _, name in top]


def _refusal(files: list[str], count: int, peaks: dict[str, int], spread: frozenset[str]) -> str:
    total, names = concurrent_peak(files, peaks, spread)
    each = " + ".join(f"{name} {peaks.get(name, UNMEASURED_MB)} MB" for name in names)
    return (
        f"no shard of {count} can hold {each}: {total} MB at the same time, over "
        f"{SHARD_PEAK_MB} MB ({CONTAINER_MB} MB container less {MARGIN_MB} MB, docs/ci-sharding.md)"
    )


def deal(
    files: Sequence[str],
    count: int,
    weights: dict[str, float],
    split: frozenset[str] | None = None,
    peaks: dict[str, int] | None = None,
    spread: frozenset[str] | None = None,
    residue: dict[str, int] | None = None,
) -> list[list[str]]:
    """Split ``files`` into ``count`` shards: heaviest file first, each to the lightest shard
    whose modules can still run at the same time in its container (``concurrent_peak``, #1230).

    A split file (``SPLIT_FILES``) is in every shard and weighs a ``count``-th of its seconds
    in each; with one shard it is just a file. ``PlanError`` names the modules no shard can hold.

    A shard with a heavy module runs ``HEAVY_WORKERS``, one with none ``LIGHT_WORKERS``
    (``workers``), so the heavy modules go to the first ``k`` shards only, and each file goes to
    the shard it ends soonest on: its seconds over its workers. ``k`` is the one whose slowest
    shard ends first (#1035): spread one or two to a shard, they took the third worker from 11
    of 12. The other shards take a file only while three whole workers still fit
    (``three_workers_mb``, #1318), so ``workers`` gives them the third the deal counts on.
    A shard is not dealt past ``SHARD_BUDGET_SECONDS`` while another can take the file.
    """
    if count < 1:
        raise ValueError("a run needs at least one shard")
    split = SPLIT_FILES if split is None else split
    whole = [name for name in files if name not in split] if count > 1 else list(files)
    divided = [name for name in files if name in split] if count > 1 else []
    peaks = load_peaks() if peaks is None else peaks
    residue = load_peaks(MODULE_RESIDUE) if residue is None else residue
    spread = (spread_files(files) if spread is None else spread) | split
    if concurrent_peak(divided, peaks, spread)[0] > SHARD_PEAK_MB:
        raise PlanError(_refusal(divided, count, peaks, spread))
    weight = {name: weights.get(name, DEFAULT_SECONDS) for name in files}
    heavy = frozenset(name for name in files if peaks.get(name, UNMEASURED_MB) > HEAVY_MB)
    if count == 1 or not heavy & set(whole) or heavy & set(divided):
        # Every shard has the same workers: the deal by seconds alone.
        return _deal_into(whole, divided, count, count, weight, heavy, peaks, spread, residue)[0]
    best: tuple[tuple[float, float, int], list[list[str]]] | None = None
    # From every shard down: the slowest shard ends sooner as the heavy modules gather, until
    # the memory bound or the budget pushes back; the first k whose slowest shard is slower ends
    # the search, a tie does not.
    for k in range(count, 0, -1):
        try:
            shards, load = _deal_into(
                whole, divided, count, k, weight, heavy, peaks, spread, residue
            )
        except PlanError:
            if best is None:
                raise
            break
        walls = [
            load[i]
            / (
                LIGHT_WORKERS
                if not heavy.intersection(shard)
                and three_workers_mb(shard, peaks, residue, spread) <= SHARD_PEAK_MB
                else HEAVY_WORKERS
            )
            for i, shard in enumerate(shards)
        ]
        score = (round(max(walls), 6), round(max(load), 6), -k)
        if best is not None and score[0] > best[0][0]:
            break
        if best is None or score < best[0]:
            best = (score, shards)
    assert best is not None
    return best[1]


def _deal_into(
    whole: list[str],
    divided: list[str],
    count: int,
    k: int,
    weight: dict[str, float],
    heavy: frozenset[str],
    peaks: dict[str, int],
    spread: frozenset[str],
    residue: dict[str, int],
) -> tuple[list[list[str]], list[float]]:
    """``deal`` with the heavy files on the first ``k`` shards: each shard's files, and seconds.

    A later shard is dealt as three workers, so a file goes there only while they fit."""
    shards: list[list[str]] = [list(divided) for _ in range(count)]
    load = [sum(weight[name] for name in divided) / count] * count
    speed = [HEAVY_WORKERS if i < k else LIGHT_WORKERS for i in range(count)]
    for name in sorted(whole, key=lambda f: (-weight[f], f)):
        room = range(k) if name in heavy else range(count)
        fits = [
            i
            for i in room
            if concurrent_peak([*shards[i], name], peaks, spread)[0] <= SHARD_PEAK_MB
            and (
                i < k
                or three_workers_mb([*shards[i], name], peaks, residue, spread) <= SHARD_PEAK_MB
            )
        ]
        if not fits:
            best = min(
                (shards[i] for i in range(k)),  # open to every file, and bounded by the peaks alone
                key=lambda shard: concurrent_peak([*shard, name], peaks, spread)[0],
            )
            raise PlanError(_refusal([*best, name], count, peaks, spread))
        within = [i for i in fits if load[i] + weight[name] <= SHARD_BUDGET_SECONDS] or fits
        soonest = min(within, key=lambda i: ((load[i] + weight[name]) / speed[i], load[i], i))
        shards[soonest].append(name)
        load[soonest] += weight[name]
    return [sorted(shard) for shard in shards], load


@functools.lru_cache(
    maxsize=1
)  # the plans of one range, of every shard, read the tree once (#1035)
def scoped_files(base: str, head: str, root: Path = REPO) -> tuple[str, ...] | None:
    """The test files the change ``base..head`` reaches (scripts/ci_select.py), or None for
    every test file: no range (a push to main, a manual run) or a diff git cannot read.
    A tuple: the selection is kept, and no caller may change it for the next."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ci_select

    chosen = ci_select.selection_for_range(base, head, root)
    return None if chosen is None else tuple(sorted(chosen))


def shards_needed(
    files: Sequence[str],
    of: int,
    weights: dict[str, float],
    peaks: dict[str, int] | None = None,
    spread: frozenset[str] | None = None,
) -> int:
    """How many of the ``of`` shards a selection is dealt to: enough that none holds more than
    ``SCOPED_SHARD_SECONDS`` of work or modules its container cannot hold at the same time, at
    least one, at most ``of``.

    The average gives the first guess; the longest-first deal can leave one shard a file over
    it, so the count grows until the deal's own heaviest shard (a split file's share included)
    is within the budget (#704).
    """
    seconds = sum(weights.get(name, DEFAULT_SECONDS) for name in files)
    count = max(1, min(of, math.ceil(seconds / SCOPED_SHARD_SECONDS)))
    peaks = load_peaks() if peaks is None else peaks
    spread = spread_files(files) if spread is None else spread
    while count < of:
        try:
            if max(_dealt_loads(files, count, weights, peaks, spread)) <= SCOPED_SHARD_SECONDS:
                break
        except PlanError:
            pass
        count += 1
    return count


def _dealt_loads(
    files: Sequence[str],
    count: int,
    weights: dict[str, float],
    peaks: dict[str, int],
    spread: frozenset[str],
) -> list[float]:
    """The seconds of work each of ``count`` shards holds when ``files`` are dealt to them."""
    return [
        sum(
            weights.get(name, DEFAULT_SECONDS) / (count if name in SPLIT_FILES and count > 1 else 1)
            for name in shard
        )
        for shard in deal(files, count, weights, peaks=peaks, spread=spread)
    ]


def plan(
    number: int, of: int, base: str = "", head: str = "", root: Path = REPO
) -> tuple[int, list[str]]:
    """``(shards, files)``: how many shards share the run, and shard ``number``'s files (none
    when the selection does not need that many shards)."""
    weights = load_weights()
    peaks = load_peaks()
    files = scoped_files(base, head, root) if base and head else None
    if files is None:
        every = collected_test_files(root)
        spread = spread_files(every, root)
        return of, deal(every, of, weights, peaks=peaks, spread=spread)[number - 1]
    spread = spread_files(files, root)
    active = shards_needed(files, of, weights, peaks, spread)
    if number > active:
        return active, []
    return active, deal(files, active, weights, peaks=peaks, spread=spread)[number - 1]


def shard_loads(
    count: int,
    root: Path = REPO,
    weights: dict[str, float] | None = None,
    split: frozenset[str] | None = None,
) -> list[float]:
    """The seconds of work each shard holds by the weights."""
    weights = load_weights() if weights is None else weights
    split = SPLIT_FILES if split is None else split
    files = collected_test_files(root)
    return [
        sum(
            weights.get(name, DEFAULT_SECONDS) / (count if name in split and count > 1 else 1)
            for name in shard
        )
        for shard in deal(
            files, count, weights, split, peaks=load_peaks(), spread=spread_files(files, root)
        )
    ]


def refresh(reports: list[Path]) -> dict[str, float]:
    """Seconds per test file from junit reports: the sum of its tests' times."""
    seconds: dict[str, float] = defaultdict(float)
    for report in reports:
        for case in ET.parse(report).getroot().iter("testcase"):
            module = (case.get("classname") or "").split(".")
            # classname is ``tests.test_x`` or ``tests.test_x.TestClass``.
            for end in range(len(module), 0, -1):
                candidate = "/".join(module[:end]) + ".py"
                if (REPO / candidate).exists():
                    seconds[candidate] += float(case.get("time") or 0)
                    break
    return {name: round(total, 1) for name, total in sorted(seconds.items())}


def plan_text(number: int, of: int, base: str = "", head: str = "") -> str:
    """Shard ``number``'s plan as ``--plan`` prints it: ``shards=<n>``, then its files in the
    order they run."""
    shards, files = plan(number, of, base, head)
    files = run_order(files, load_weights(), spread_files(files))
    return "\n".join([f"shards={shards}", *files])


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except PlanError as refusal:
        print(f"the plan cannot run: {refusal}", file=sys.stderr)
        return 1


def _main(argv: list[str] | None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--shard", help="1..N, or 'all' for every test file")
    parser.add_argument("--of", type=int, default=0, help="the number of shards (N)")
    parser.add_argument("--refresh", nargs="+", type=Path, metavar="JUNIT")
    parser.add_argument("--plan", help="shard K: print `shards=<n>`, then its files")
    parser.add_argument(
        "--plans-out",
        type=Path,
        metavar="DIR",
        help="write every shard's plan, as --plan K --of N prints it, to DIR/test-plan-K.txt",
    )
    parser.add_argument(
        "--base", default="", help="base of the change; with --head, scope the files"
    )
    parser.add_argument("--head", default="", help="head of the change")
    parser.add_argument(
        "--workers", nargs="+", metavar="FILE", help="print the worker count for these files"
    )
    parser.add_argument("--refresh-peaks", nargs="+", type=Path, metavar="PEAKS_JSON")
    parser.add_argument("--peaks", type=Path, default=MODULE_PEAKS, help="the module peak table")
    parser.add_argument("--refresh-residue", nargs="+", type=Path, metavar="RESIDUE_JSON")
    parser.add_argument(
        "--residue", type=Path, default=MODULE_RESIDUE, help="the module residue table"
    )
    args = parser.parse_args(argv)
    if args.workers:
        cap = os.environ.get(WORKERS_ENV)
        count, why = workers(args.workers, load_peaks(args.peaks), cap, load_peaks(args.residue))
        print(why, file=sys.stderr)
        if count is not None:
            print(count)
        return 0
    if args.refresh_peaks:
        table = refresh_peaks(args.refresh_peaks)
        args.peaks.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {args.peaks}")
        return 0
    if args.refresh_residue:
        table = refresh_residue(args.refresh_residue)
        args.residue.write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {args.residue}")
        return 0
    if args.plans_out:
        if args.of < 1:
            parser.error("give --plans-out DIR --of N")
        # Every plan before any file: a plan that fails leaves no directory to upload.
        texts = [plan_text(k, args.of, args.base, args.head) for k in range(1, args.of + 1)]
        args.plans_out.mkdir(parents=True, exist_ok=True)
        for number, text in enumerate(texts, 1):
            path = args.plans_out / f"test-plan-{number}.txt"
            path.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {len(texts)} plans to {args.plans_out}; {texts[0].splitlines()[0]}")
        return 0
    if args.plan == "all":  # a local run: every test file, one shard
        every = collected_test_files()
        ordered = run_order(every, load_weights(), spread_files(every))
        print("\n".join(["shards=1", *ordered]))
        return 0
    if args.plan:
        if not args.plan.isdigit() or not 1 <= int(args.plan) <= max(args.of, 0):
            parser.error("give --plan K --of N with K in 1..N")
        print(plan_text(int(args.plan), args.of, args.base, args.head))
        return 0
    if args.refresh:
        WEIGHTS.write_text(json.dumps(refresh(args.refresh), indent=1) + "\n", encoding="utf-8")
        print(f"wrote {WEIGHTS}")
        return 0
    if args.shard == "all":
        print("\n".join(collected_test_files()))
        return 0
    if not args.shard or not args.shard.isdigit() or args.of < 1:
        parser.error("give --shard K --of N, or --shard all")
    number = int(args.shard)
    if not 1 <= number <= args.of:
        parser.error(f"shard {number} is not in 1..{args.of}")
    print("\n".join(plan(number, args.of, args.base, args.head)[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
