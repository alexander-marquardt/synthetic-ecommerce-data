"""The ``shuffled`` job deals a pull request's changed test files into groups within a budget by
the weights, and reads the change from the merge's first parent (#1051, the #1289 seed-cap
finding).

#1289 changed 42 test files that weigh 1427 s by its merge's ``scripts/ci_shard_weights.json``,
2.4 times the pass's 10 min seed cap, which stays (elastic/prism#15203): every seed of one
process holding them all timed out with no order dependence. And the job diffed from the PR's
recorded base sha while it checked out GitHub's merge with a newer main, so 10 of the 52 files
it ran were main's.
``scripts/shuffled_groups.py`` plans the groups and the base; the step runs agent-ops' pass once
per group with the other groups' files deselected. These tests feed #1289's recorded files
through the deal, build a merge in a throwaway repository for the base, and run the job's step
as ``scripts/local_ci_jobs.py`` emits it with a planted pass.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import local_ci_jobs  # noqa: E402

CI = REPO / ".github" / "workflows" / "ci.yaml"
IMAGE_PASS = "/opt/shuffled-pass/shuffled_pass.py"
PLANNER = "scripts/shuffled_groups.py"
#: #1289's changed test files with their weights, read on 2026-11-28 from GitHub's merge of its
#: head 21d7d45e005c into main fff3545d0c7c (that merge's own weights table).
RECORDED_1289 = json.loads((REPO / "tests/data/shuffled_1289/changed_test_files.json").read_text())
#: agent-ops vm/shuffled_pass.py's SEED_TIMEOUT_S, and #790's measured rate: 48 changed files of
#: 623.5 s by the weights took 484 s a seed with 8 seeds side by side in the runner's caps.
SEED_CAP_S = 600
SECONDS_A_WEIGHT_SECOND = 484 / 623.5

#: Records every call's argv (one JSON line each), prints FAKE_LAST and exits FAKE_RC.
FAKE_PASS = """\
import json, os, sys
with open(os.environ["FAKE_RECORD"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
with open(os.environ["FAKE_RECORD"] + ".env", "a") as f:
    names = ("RETAIL_FIGURES_CACHE", "SHARED_BUILDS_DIR")
    f.write(json.dumps({n: os.environ.get(n) for n in names}) + "\\n")
print(os.environ["FAKE_LAST"])
sys.exit(int(os.environ["FAKE_RC"]))
"""


def _planner():
    """The planner module, imported here so that a tree without it fails each test on this
    assertion rather than failing the file's collection."""
    assert (REPO / PLANNER).is_file(), f"{PLANNER}, the shuffled job's planner, is missing"
    import shuffled_groups

    return shuffled_groups


def test_1289s_42_files_deal_into_groups_that_each_fit_the_budget():
    shuffled_groups = _planner()
    weights = RECORDED_1289["weights"]
    files = sorted(weights)
    assert len(files) == 42
    # All in one process, as main's step ran them: about 1107 s a seed, past the cap.
    assert sum(weights.values()) * SECONDS_A_WEIGHT_SECOND > 1.5 * SEED_CAP_S

    groups = shuffled_groups.deal(files, weights)

    assert sorted(f for g in groups for f in g) == files, "every file in exactly one group"
    loads = [sum(weights[f] for f in g) for g in groups]
    assert len(groups) == 4
    assert max(loads) <= shuffled_groups.GROUP_BUDGET_SECONDS
    assert max(loads) * SECONDS_A_WEIGHT_SECOND < 0.6 * SEED_CAP_S
    assert shuffled_groups.deal(files, weights) == groups, "the same files deal the same way"


def test_a_file_over_the_budget_gets_a_group_of_its_own_and_no_files_no_group():
    shuffled_groups = _planner()
    weights = {"tests/test_big.py": 900.0, "tests/test_a.py": 100.0, "tests/test_b.py": 100.0}
    groups = shuffled_groups.deal(sorted(weights), weights, budget=450.0)
    assert ["tests/test_big.py"] in groups
    assert sorted(f for g in groups for f in g) == sorted(weights)
    assert shuffled_groups.deal([], weights) == []
    # A new file with no weight counts DEFAULT_SECONDS, so a light change stays one group.
    assert shuffled_groups.deal(["tests/test_new.py"], {}) == [["tests/test_new.py"]]


def _git(root: Path, *args: str) -> str:
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.invalid",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.invalid",
    }
    done = subprocess.run(
        ["git", "-C", str(root), *args], env=env, capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def _commit(root: Path, files: dict[str, str], message: str) -> str:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def merge_checkout(tmp_path: Path) -> dict[str, str | Path]:
    """GitHub's checkout of a pull request: its merge into a main newer than the PR's base.

    The PR adds two test files; main, after the PR's base, adds one of its own."""
    root = tmp_path / "checkout"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    weights = {
        "tests/test_pr_one.py": 400.0,
        "tests/test_pr_two.py": 400.0,
        "tests/test_main_new.py": 10.0,
    }
    base = _commit(
        root,
        {"tests/test_old.py": "", "scripts/ci_shard_weights.json": json.dumps(weights)},
        "base",
    )
    _git(root, "switch", "-q", "-c", "pr")
    head = _commit(
        root, {"tests/test_pr_one.py": "", "tests/test_pr_two.py": "", "README": ""}, "pr"
    )
    _git(root, "switch", "-q", "main")
    tip = _commit(root, {"tests/test_main_new.py": ""}, "main moves on")
    _git(root, "merge", "-q", "--no-ff", "-m", "Merge pr into main", "pr")
    return {"root": root, "base": base, "head": head, "tip": tip}


def test_a_pull_requests_change_is_read_from_the_merges_first_parent(merge_checkout):
    shuffled_groups = _planner()
    root, base, tip = merge_checkout["root"], merge_checkout["base"], merge_checkout["tip"]
    got, groups = shuffled_groups.plan(root, base)
    assert got == tip
    assert sorted(f for g, _, _ in groups for f in g) == [
        "tests/test_pr_one.py",
        "tests/test_pr_two.py",
    ]
    # The recorded base would count main's newer file as the PR's own.
    assert "tests/test_main_new.py" in shuffled_groups.changed_test_files(root, base)


def test_a_dispatched_runs_base_wins_and_a_checkout_with_no_merge_keeps_the_given_base(
    merge_checkout,
):
    shuffled_groups = _planner()
    root, base, head = merge_checkout["root"], merge_checkout["base"], merge_checkout["head"]
    assert shuffled_groups.choose_base(root, "ignored", dispatched_base=base) == base
    _git(root, "switch", "-q", "--detach", head)
    assert shuffled_groups.choose_base(root, base) == base


def _run_step(root: Path, tmp_path: Path, rc: int = 0, dispatched_base: str = ""):
    """-> (exit status, output, summary lines, each pass call's argv).

    With ``dispatched_base``, as merge_pr.sh's dispatched run: no pull request in the event, so
    ``github.event.pull_request.base.sha || inputs.base`` and ``inputs.base`` are both that sha."""
    job = yaml.safe_load(CI.read_text())["jobs"]["shuffled"]
    base = "7c879826ecd3"
    if dispatched_base:
        base = dispatched_base
        for step in job["steps"]:
            if "run" in step:
                step["run"] = step["run"].replace("${{ inputs.base }}", dispatched_base)
    script = local_ci_jobs.emit("shuffled", job, base, "21d7d45e005c")
    assert IMAGE_PASS in script and f"python3 {PLANNER} " in script
    planted = tmp_path / "shuffled_pass.py"
    planted.write_text(FAKE_PASS)
    script = script.replace(IMAGE_PASS, str(planted)).replace(
        f"python3 {PLANNER} ", f"python3 {REPO / PLANNER} "
    )
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "uv").write_text("#!/bin/sh\nexit 0\n")
    (bin_dir / "uv").chmod(0o755)
    summary, record = tmp_path / "summary.md", tmp_path / "record.jsonl"
    env = {
        **{
            k: v
            for k, v in os.environ.items()
            if k not in ("PYTEST_ADDOPTS", "RETAIL_FIGURES_CACHE", "SHARED_BUILDS_DIR")
        },  # fmt: skip
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "GITHUB_STEP_SUMMARY": str(summary),
        "FAKE_RECORD": str(record),
        "FAKE_LAST": "shuffled pass: success: shuffled 2 test files, 8 seeds 1..8 ok (9s)",
        "FAKE_RC": str(rc),
    }
    done = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
        cwd=root, env=env, capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    calls = (
        [json.loads(line) for line in record.read_text().splitlines()] if record.exists() else []
    )
    lines = summary.read_text().splitlines() if summary.exists() else []
    return done.returncode, done.stdout + done.stderr, lines, calls


def _deselected(argv: list[str]) -> list[str]:
    pytest_cmd = shlex.split(argv[argv.index("--pytest") + 1])
    return [pytest_cmd[i + 1] for i, arg in enumerate(pytest_cmd) if arg == "--deselect"]


def test_the_step_runs_the_pass_once_a_group_from_the_first_parent_and_names_each_group(
    merge_checkout, tmp_path
):
    """Two files of 400 s each overflow one 450 s group: two runs of the pass, each deselecting the
    other group's file, both from main's tip, and a summary line per group above its seeds."""
    status, out, lines, calls = _run_step(merge_checkout["root"], tmp_path)
    assert status == 0, out
    assert len(calls) == 2
    for argv in calls:
        assert argv[argv.index("--base") + 1] == merge_checkout["tip"]
        assert argv[argv.index("--key") + 1] == "21d7d45e005c"
    assert _deselected(calls[0])[-1:] == ["tests/test_pr_two.py"]
    assert _deselected(calls[1])[-1:] == ["tests/test_pr_one.py"]
    assert "tests/test_merge_pr.py" in _deselected(calls[0]), (
        "the over_budget list stays deselected"
    )
    last = "shuffled pass: success: shuffled 2 test files, 8 seeds 1..8 ok (9s)"
    assert lines[1:] == [
        "shuffled pass: group 1 of 2, 1 test files (400 s by the weights; the other groups' files "
        "deselected): tests/test_pr_one.py",
        last,
        "shuffled pass: group 2 of 2, 1 test files (400 s by the weights; the other groups' files "
        "deselected): tests/test_pr_two.py",
        last,
    ]


def test_a_file_the_weights_understate_counts_its_serial_seconds(tmp_path):
    """A shard's worker replays a build an earlier file left, and a seed's one process does not:
    the three merge-script files weigh 231 s and take 489 s in a seed. With a 200 s file beside
    them the weights alone make one group, 689 s in one seed, past the 600 s cap."""
    weights = {
        "tests/test_merge_pr_github_ci_348.py": 79.0,
        "tests/test_merge_pr_local_ci_guard_366.py": 84.1,
        "tests/test_merge_pr_red_log_453.py": 68.3,
        "tests/test_pr.py": 200.0,
    }
    root = tmp_path / "checkout"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    base = _commit(root, {"scripts/ci_shard_weights.json": json.dumps(weights)}, "base")
    _commit(root, dict.fromkeys(weights, ""), "pr")
    _, groups = _planner().plan(root, base)
    assert len(groups) == 2
    assert sorted(f for files, _, _ in groups for f in files) == sorted(weights)
    assert sum(seconds for _, _, seconds in groups) == 173 + 185 + 131 + 200


def test_each_serial_figure_is_the_measured_one_in_the_docs_and_over_the_weight():
    """A figure the weights have caught up with holds nothing: drop it."""
    docs = (REPO / "docs" / "ci-sharding.md").read_text()
    measured = {
        f: float(s) for f, s in re.findall(r"^\| `(tests/[^`]+)` \| (\d+) \|", docs, re.MULTILINE)
    }
    serial = _planner().SERIAL_SECONDS
    assert serial == {f: measured.get(f) for f in serial}
    weights = json.loads((REPO / "scripts/ci_shard_weights.json").read_text())
    assert [f for f, s in serial.items() if s <= weights[f]] == []


def test_a_weight_over_the_serial_figure_wins(tmp_path):
    """A refreshed weight that has grown past the recorded serial seconds is the newer figure."""
    weights = {"tests/test_merge_pr_red_log_453.py": 300.0}
    root = tmp_path / "checkout"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    base = _commit(root, {"scripts/ci_shard_weights.json": json.dumps(weights)}, "base")
    _commit(root, dict.fromkeys(weights, ""), "pr")
    _, groups = _planner().plan(root, base)
    assert [seconds for _, _, seconds in groups] == [300.0]


@pytest.fixture
def dispatched_checkout(tmp_path: Path) -> dict[str, str | Path]:
    """merge_pr.sh --github-ci's checkout: main merged into the head, so the first parent is the
    head, and the run names the main it merged as inputs.base. The PR changes two test files and
    tests/test_merge_pr.py, one of the step's over_budget files; main adds one of its own."""
    root = tmp_path / "dispatched"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    weights = {
        "tests/test_pr_one.py": 400.0,
        "tests/test_pr_two.py": 400.0,
        "tests/test_main_new.py": 10.0,
    }
    _commit(
        root,
        {"tests/test_old.py": "", "scripts/ci_shard_weights.json": json.dumps(weights)},
        "base",
    )
    _git(root, "switch", "-q", "-c", "pr")
    files = {"tests/test_pr_one.py": "", "tests/test_pr_two.py": "", "tests/test_merge_pr.py": ""}
    head = _commit(root, files, "pr")
    _git(root, "switch", "-q", "main")
    tip = _commit(root, {"tests/test_main_new.py": ""}, "main moves on")
    _git(root, "switch", "-q", "pr")
    _git(root, "merge", "-q", "--no-ff", "-m", "Merge main into pr", "main")
    return {"root": root, "head": head, "tip": tip}


def test_a_dispatched_run_reads_from_inputs_base_and_leaves_the_over_budget_files_out(
    dispatched_checkout, tmp_path
):
    """The step's own planner arguments: without --dispatched-base the base would be the merge's
    first parent, the head, and the run would check main's file alone; without --leave-out the
    over_budget file would join a group and its line would name it."""
    root, tip = dispatched_checkout["root"], dispatched_checkout["tip"]
    status, out, lines, calls = _run_step(root, tmp_path, dispatched_base=tip)
    assert status == 0, out
    assert len(calls) == 2
    for argv in calls:
        assert argv[argv.index("--base") + 1] == tip
        assert "tests/test_merge_pr.py" in _deselected(argv)
    last = "shuffled pass: success: shuffled 2 test files, 8 seeds 1..8 ok (9s)"
    assert lines[1:] == [
        "shuffled pass: group 1 of 2, 1 test files (400 s by the weights; the other groups' files "
        "deselected): tests/test_pr_one.py",
        last,
        "shuffled pass: group 2 of 2, 1 test files (400 s by the weights; the other groups' files "
        "deselected): tests/test_pr_two.py",
        last,
    ]


def test_a_red_group_fails_the_job_and_runs_no_further_group(merge_checkout, tmp_path):
    status, out, lines, calls = _run_step(merge_checkout["root"], tmp_path, rc=1)
    assert status == 1, out
    assert len(calls) == 1
    assert lines[1].startswith("shuffled pass: group 1 of 2,") and len(lines) == 3


def test_the_job_downloads_the_ceiling_catalogue_jobs_builds_as_the_tests_job_does():
    """The weights are measured with the ceiling and 100K builds read from the ceiling-catalogue
    job's artifacts; a seed that builds them itself does not fit them: #1289's first group, 356 s
    by the weights, timed out at its first seed in the runner's caps."""
    job = yaml.safe_load(CI.read_text())["jobs"]["shuffled"]
    assert job.get("needs") == "ceiling-catalogue"
    downloads = {
        s["with"]["name"]: s["with"]["path"]
        for s in job["steps"]
        if s.get("uses", "").startswith("actions/download-artifact")
    }
    assert downloads == {
        "ceiling-catalogue": "build/ceiling",
        "hundred-k-builds": "build/hundred_k",
    }


def test_each_run_of_the_pass_reads_the_downloaded_builds(merge_checkout, tmp_path):
    root = merge_checkout["root"]
    (root / "build/ceiling").mkdir(parents=True)
    (root / "build/ceiling/figures.json").write_text("{}")
    (root / "build/hundred_k").mkdir()
    status, out, _, calls = _run_step(root, tmp_path)
    assert status == 0, out
    seen = [json.loads(line) for line in (tmp_path / "record.jsonl.env").read_text().splitlines()]
    assert len(seen) == len(calls) == 2
    assert all(
        e == {"RETAIL_FIGURES_CACHE": str(root / "build/ceiling"),
              "SHARED_BUILDS_DIR": str(root / "build/hundred_k")}
        for e in seen
    ), seen  # fmt: skip
