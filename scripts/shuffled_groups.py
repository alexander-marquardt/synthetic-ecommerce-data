#!/usr/bin/env python3
"""The ``shuffled`` job's plan: the base it reads the change from, its groups of files (#1051).

    shuffled_groups.py --base <PR base sha> [--dispatched-base <sha>] [--leg K --legs N]
        [--leave-out FILE...]

The job runs agent-ops' shuffled pass from the runner image (``/opt/shuffled-pass/``, never a
copy here): one process per seed, the changed test files all in it, 10 minutes a seed
(``SEED_TIMEOUT_S``, a cap that stays: elastic/prism#15203). #1289 changed 42 test files that
weigh 1427 s by its merge's own ``scripts/ci_shard_weights.json``, 2.4 times the cap, so every
seed timed out with no order dependence at all. This script deals the changed files into groups
within ``GROUP_BUDGET_SECONDS`` by the weights, and the step runs the pass once per group with
the other groups' files deselected, so no file leaves the order check. A group within the budget
fits a seed only at #790's rate, which did not hold on #1289 (agent-ops#3586, the comment at
``GROUP_BUDGET_SECONDS``).

Each group runs in a job of its own: the job is a matrix of ``--legs`` legs, and group n goes to
leg (n - 1) mod N + 1, so each group, and so each changed file, is in exactly one leg. The pass
fits one generator seed at a time in the runner's 4 CPU / 6 GB (agent-ops#3610), so #1289's 4
groups took 403 + 386 + 342 + 372 s back to back in one job, past its 25 min; side by side, each
leg holds one. A plan with more groups than legs puts two in a leg, back to back. A local run
is ``--leg all``: every group, one after the other.

It prints the base on the first line, ``groups=<the plan's count>`` on the second, then one line
for each of this leg's groups, four tab-separated fields: the group's number, its files, the
other groups' files (to deselect), and its seconds by the weights. With no changed test file,
or no history to read it from, the plan is one group with no file, in leg 1: that leg runs the
pass once, as before, and the pass reports what it finds. A leg with no line runs no test.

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
#: Seconds of a seed that holds the file alone, for the files the weights understate: a shard's
#: worker replays builds its earlier files left (#790), and a seed's one process starts with none.
#: Measured one seed at a time in 4 CPU / 6 GB (docs/ci-sharding.md, "The files left out").
SERIAL_SECONDS = {
    "tests/test_catalog_titles.py": 68.0,
    "tests/test_merge_pr_github_ci_348.py": 173.0,
    "tests/test_merge_pr_local_ci_guard_366.py": 185.0,
    "tests/test_merge_pr_red_log_453.py": 131.0,
    "tests/test_retail_scale.py": 196.0,
}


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
    weights.update({f: max(s, weights.get(f, 0.0)) for f, s in SERIAL_SECONDS.items()})
    groups = deal(files, weights, budget)
    return base, [
        (g, sorted(set(files) - set(g)), sum(weights.get(f, DEFAULT_SECONDS) for f in g))
        for g in groups
    ]


def leg_groups(
    groups: Sequence[tuple[list[str], list[str], float]], leg: str, legs: int
) -> list[tuple[int, list[str], list[str], float]]:
    """-> (number, files, other files, seconds) of each group of ``leg`` (``all``: every group);
    no group at all is one group with no file, in leg 1."""
    numbered = list(enumerate(groups or [([], [], 0.0)], 1))
    if leg == "all":
        return [(n, *g) for n, g in numbered]
    return [(n, *g) for n, g in numbered if (n - 1) % legs + 1 == int(leg)]


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=".", help="the checkout (default: .)")
    ap.add_argument("--base", required=True, help="the pull request's recorded base sha")
    ap.add_argument(
        "--dispatched-base", default="", help="a dispatched run's inputs.base (it wins)"
    )
    ap.add_argument("--leave-out", nargs="*", default=[], help="files the step deselects anyway")
    ap.add_argument("--leg", default="all", help="this job's leg, 1 to --legs, or all (default)")
    ap.add_argument("--legs", type=int, default=1, help="the matrix's leg count (default: 1)")
    args = ap.parse_args(argv)
    if args.leg != "all" and not (args.leg.isdigit() and 1 <= int(args.leg) <= args.legs):
        ap.error(f"--leg takes 1 to {args.legs} or all, not {args.leg!r}")
    base, groups = plan(Path(args.root).resolve(), args.base, args.dispatched_base, args.leave_out)
    print(base)
    print(f"groups={len(groups)}")
    for number, files, others, seconds in leg_groups(groups, args.leg, args.legs):
        if any(c.isspace() for f in files for c in f):
            raise SystemExit(f"shuffled_groups.py: a test file name holds a space: {files}")
        print(f"{number}\t{' '.join(files)}\t{' '.join(others)}\t{seconds:.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
