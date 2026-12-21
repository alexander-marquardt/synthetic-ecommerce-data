"""No merged-tree check file keeps its minutes on one worker (#1035).

A push run on ``main`` has more runner jobs than the CI host has slots: the 12 ``tests`` shards,
the two ``ceiling-catalogue`` legs and ``main-merged-tree``. The shards that find no free slot
start when one of those three ends, and the last of them ends the run. ``main-merged-tree``
runs ``scripts/merge_pr.sh --print-checks`` on the runner's 2 workers under ``--dist
loadgroup``, where a module's tests stay on one worker, so its heaviest grouped file sets how
long the job holds its slot. ``tests/test_type_seam.py`` (300 s of the weights) held it about
6 minutes, and the shard waiting on it ended the run (docs/ci-sharding.md, "The merged-tree
job holds a slot").

A check file over :data:`GROUP_BUDGET_SECONDS` of ``scripts/ci_shard_weights.json`` spreads over
the workers (``XDIST_SPREAD = True``, ``tests/xdist_groups.py``), and the job runs
:data:`MERGED_TREE_WORKERS` workers, one per CPU of its container, while the highest recorded
peaks (``scripts/ci_module_peaks.json``) of that many check modules at once fit the container
less its margin (``ci_shards.SHARD_PEAK_MB``). It times nothing: it reads the committed check
list, weights, peaks, modules and workflow.
"""

from __future__ import annotations

import importlib.util
import json
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
WEIGHTS = REPO / "scripts" / "ci_shard_weights.json"
WORKFLOW = REPO / ".github" / "workflows" / "ci.yaml"

_spec = importlib.util.spec_from_file_location("ci_shards", REPO / "scripts" / "ci_shards.py")
assert _spec is not None and _spec.loader is not None
ci_shards = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("ci_shards", ci_shards)
_spec.loader.exec_module(ci_shards)

#: Two minutes of the weights' seconds: about what the other check files take together on the
#: job's second worker, so no one file outlasts the rest of the list.
GROUP_BUDGET_SECONDS = 120.0

#: The self-hosted container's ``--cpus 4`` (agent-ops ``vm/ci_runner/runner.conf``). ``-n auto``
#: takes the runner's cap of 2 (``PYTEST_XDIST_AUTO_NUM_WORKERS``), which is set for the shards'
#: memory, not these checks'.
MERGED_TREE_WORKERS = 4


def merged_tree_checks() -> list[str]:
    """The files the ``main-merged-tree`` job runs, as it asks for them."""
    out = subprocess.run(
        ["bash", str(REPO / "scripts" / "merge_pr.sh"), "--print-checks"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [line for line in out.splitlines() if line.strip()]


def held_on_one_worker(
    checks: list[str], weights: dict[str, float], spread: frozenset[str]
) -> dict[str, float]:
    """The check files over the budget whose tests stay on one worker, and their seconds."""
    return {
        name: weights[name]
        for name in checks
        if weights.get(name, 0.0) > GROUP_BUDGET_SECONDS and name not in spread
    }


def test_no_merged_tree_check_over_the_budget_stays_on_one_worker() -> None:
    checks = merged_tree_checks()
    assert checks, "scripts/merge_pr.sh --print-checks printed no check"
    weights = json.loads(WEIGHTS.read_text(encoding="utf-8"))
    held = held_on_one_worker(checks, weights, ci_shards.spread_files(checks, REPO))
    assert held == {}, (
        f"over {GROUP_BUDGET_SECONDS:.0f} s on one worker of main-merged-tree: {held}. Set "
        "XDIST_SPREAD = True in the module if its tests share no fixture, or cut its seconds."
    )


def test_a_heavy_grouped_check_is_caught_and_a_spread_one_is_not() -> None:
    """The guard bites: a grouped 200 s file is named; a spread one and a 120 s one are not."""
    checks = ["tests/a.py", "tests/b.py", "tests/c.py"]
    weights = {"tests/a.py": 200.0, "tests/b.py": 200.0, "tests/c.py": 120.0}
    assert held_on_one_worker(checks, weights, frozenset({"tests/b.py"})) == {"tests/a.py": 200.0}


def merged_tree_workers() -> str | None:
    """The ``-n`` the ``main-merged-tree`` job's pytest starts with, or None."""
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    tokens = shlex.split(str(workflow["jobs"]["main-merged-tree"]["env"]["PYTEST_ADDOPTS"]))
    for flag, value in zip(tokens, tokens[1:], strict=False):
        if flag in ("-n", "--numprocesses"):
            return value
    return None


def together_peak(
    checks: list[str], peaks: dict[str, int], spread: frozenset[str], workers: int
) -> int:
    """The most MB ``workers`` workers can hold at once: each runs one module at a time, and a
    spread file's tests run on every worker, so it counts on each."""
    running = sorted(
        (
            peaks.get(name, ci_shards.UNMEASURED_MB)
            for name in checks
            for _ in range(workers if name in spread else 1)
        ),
        reverse=True,
    )
    return sum(running[:workers])


def test_the_merged_tree_job_runs_a_worker_per_cpu_within_the_container() -> None:
    assert merged_tree_workers() == str(MERGED_TREE_WORKERS), (
        "main-merged-tree's PYTEST_ADDOPTS should start one worker per container CPU: "
        f"-n {MERGED_TREE_WORKERS}"
    )
    checks = merged_tree_checks()
    peaks = json.loads(ci_shards.MODULE_PEAKS.read_text(encoding="utf-8"))
    spread = ci_shards.spread_files(checks, REPO)
    peak = together_peak(checks, peaks, spread, MERGED_TREE_WORKERS)
    assert peak <= ci_shards.SHARD_PEAK_MB, (
        f"{MERGED_TREE_WORKERS} workers of main-merged-tree can hold {peak} MB at once, over "
        f"{ci_shards.SHARD_PEAK_MB}: run fewer, or cut the heaviest check module"
    )


def test_the_peak_counts_a_spread_check_on_every_worker() -> None:
    peaks = {"tests/a.py": 1000, "tests/b.py": 300, "tests/c.py": 200}
    checks = list(peaks)
    assert together_peak(checks, peaks, frozenset(), 2) == 1300
    assert together_peak(checks, peaks, frozenset({"tests/a.py"}), 2) == 2000
    assert together_peak(["tests/new.py"], peaks, frozenset(), 2) == ci_shards.UNMEASURED_MB
