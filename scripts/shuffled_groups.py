#!/usr/bin/env python3
"""The ``shuffled`` job's plan: the base it reads the change from, its groups of files (#1051).

    shuffled_groups.py --base <PR base sha> [--dispatched-base <sha>] [--leave-out FILE...]

The job runs agent-ops' shuffled pass from the runner image (``/opt/shuffled-pass/``, never a
copy here): one process per seed, the changed test files all in it, 10 minutes a seed
(``SEED_TIMEOUT_S``, a cap that stays: elastic/prism#15203). #1289 changed 42 test files that
weigh 1427 s by its merge's own ``scripts/ci_shard_weights.json``, 2.4 times the cap, so every
seed timed out with no order dependence at all. This script deals the changed files into groups
within ``GROUP_BUDGET_SECONDS`` by the weights, and the step runs the pass once per group with
the other groups' files deselected, so no file leaves the order check. A group within the budget
fits a seed only at #790's rate, which did not hold on #1289 (agent-ops#3586, the comment at
``GROUP_BUDGET_SECONDS``).

It prints the base on the first line, then one line a group, three tab-separated fields: the
group's files, the other groups' files (to deselect), and the group's seconds by the weights.
No group line means no changed test file, or no history to read it from; the step then runs
the pass once, as before, and the pass reports what it finds.

The base: on a pull request GitHub checks out its merge of the head into the base branch's
tip, which can be newer than the PR's recorded base sha, so a diff from that sha counts main's
newer test files as the PR's own (10 of #1289's 52). The merge's first parent is that tip, and
it is the base here. A dispatched run (``merge_pr.sh --github-ci``) names the main it merged as
``inputs.base``, and its checkout merges main into the head, so its first parent is the head:
``--dispatched-base`` wins. A checkout that is no merge keeps ``--base``.

The pass gets the same base, so both read one diff. The file rule is the pass's own
(``is_test_file`` in agent-ops ``vm/shuffled_pass.py``): a file the pass runs and this script
misses would sit in every group, checked more often, never less; a deselected file the pass
does not collect deselects nothing. docs/ci-sharding.md, "The ``shuffled`` job".
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ci_shards import DEFAULT_SECONDS, load_weights  # noqa: E402

#: Seconds of weight (``scripts/ci_shard_weights.json``) a group may hold. Measured: #790's 48
#: changed test files, 623.5 s by the weights, took 484 s a seed with the pass's 8 seeds side by
#: side in the runner's ``--cpus 4 --memory 6g`` (0.78 s a weight second), so at that rate a
#: group at this budget would take about 350 s a seed, 250 s under the 600 s cap. That rate did
#: not hold on #1289: a 356 s group took 722 s for one serial seed and timed out with 8 side by
#: side, from fixture rebuilds the weights cannot see (agent-ops#3586).
GROUP_BUDGET_SECONDS = 450.0
WEIGHTS = "scripts/ci_shard_weights.json"


def is_test_file(path: str) -> bool:
    name = PurePosixPath(path).name
    return name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py"))


def _git(root: Path, *args: str) -> str | None:
    done = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=False
    )
    return done.stdout.strip() if done.returncode == 0 else None


def choose_base(root: Path, base: str, dispatched_base: str = "") -> str:
    """The dispatched run's base, else a merge checkout's first parent, else ``base``."""
    if dispatched_base:
        return dispatched_base
    if _git(root, "rev-parse", "-q", "--verify", "HEAD^2^{commit}"):
        return _git(root, "rev-parse", "HEAD^1") or base
    return base


def changed_test_files(root: Path, base: str) -> list[str] | None:
    """The test files ``HEAD`` adds, changes or renames against ``base`` that exist at ``HEAD``;
    None when git cannot tell."""
    out = _git(root, "diff", "--name-only", "-z", "-M", "--diff-filter=AMR", base, "HEAD")
    if out is None:
        return None
    return sorted(p for p in out.split("\0") if p and is_test_file(p) and (root / p).is_file())


def deal(
    files: Sequence[str], weights: dict[str, float], budget: float = GROUP_BUDGET_SECONDS
) -> list[list[str]]:
    """``files`` in the fewest groups the longest-first deal keeps each within ``budget``.

    Heaviest file first, each to the lightest group so far, ties to the lower group; a file over
    the budget alone gets a group of its own (the step's ``over_budget`` list is for those)."""
    weight = {f: weights.get(f, DEFAULT_SECONDS) for f in files}
    order = sorted(files, key=lambda f: (-weight[f], f))
    count = max(1, math.ceil(sum(weight.values()) / budget)) if files else 0
    while True:
        groups: list[list[str]] = [[] for _ in range(count)]
        loads = [0.0] * count
        for f in order:
            i = min(range(count), key=lambda k: (loads[k], k))
            groups[i].append(f)
            loads[i] += weight[f]
        if count >= len(files) or all(
            load <= budget or len(g) == 1 for g, load in zip(groups, loads, strict=True)
        ):
            return [sorted(g) for g in groups]
        count += 1


def plan(
    root: Path,
    base: str,
    dispatched_base: str = "",
    leave_out: Sequence[str] = (),
    budget: float = GROUP_BUDGET_SECONDS,
) -> tuple[str, list[tuple[list[str], list[str], float]]]:
    """-> (the base, [(a group's files, the other groups' files, the group's seconds)])."""
    base = choose_base(root, base, dispatched_base)
    files = changed_test_files(root, base)
    if not files:
        return base, []
    files = [f for f in files if f not in set(leave_out)]
    weights = load_weights(root / WEIGHTS)
    groups = deal(files, weights, budget)
    return base, [
        (g, sorted(set(files) - set(g)), sum(weights.get(f, DEFAULT_SECONDS) for f in g))
        for g in groups
    ]


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=".", help="the checkout (default: .)")
    ap.add_argument("--base", required=True, help="the pull request's recorded base sha")
    ap.add_argument(
        "--dispatched-base", default="", help="a dispatched run's inputs.base (it wins)"
    )
    ap.add_argument("--leave-out", nargs="*", default=[], help="files the step deselects anyway")
    args = ap.parse_args(argv)
    base, groups = plan(Path(args.root).resolve(), args.base, args.dispatched_base, args.leave_out)
    print(base)
    for files, others, seconds in groups:
        if any(c.isspace() for f in files for c in f):
            raise SystemExit(f"shuffled_groups.py: a test file name holds a space: {files}")
        print(f"{' '.join(files)}\t{' '.join(others)}\t{seconds:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
