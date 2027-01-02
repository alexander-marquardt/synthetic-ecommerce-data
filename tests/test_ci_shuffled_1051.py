"""A pull request's changed test files run again in seeded orders: the ``shuffled`` job (#1051).

The ``tests`` job runs every file in one fixed order, so on 2026-11-16 a test that passed only after
another one had run in its process passed on its PR (#988) and turned main red (#1040). The pass is
agent-ops' (agent-ops#1936), root-owned in the CI runner image at ``/opt/shuffled-pass/``, never a
copy here. These tests run the job's step as ``scripts/local_ci_jobs.py`` emits it, with a planted
pass and a planted ``uv`` in place of the image's, and read what it prints, what it exits and what
it writes to the check's summary.
"""

from __future__ import annotations

import hashlib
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
CI = REPO / ".github" / "workflows" / "ci.yaml"
CONFIG = REPO / "scripts" / "merge_pr" / "config.sh"
IMAGE_PASS = "/opt/shuffled-pass/shuffled_pass.py"
BASE, HEAD = "73fb676d40e6", "391c047b3d0c"
#: The files the step leaves out of the pass: each takes over 1 min alone, serially. A seed gets
#: 10 min for all the changed files at once, with 8 seeds side by side: on this PR a seed holding
#: test_merge_pr_local_ci_guard_366.py (356 s) and test_merge_pr_red_log_453.py (121 s) timed out.
#: test_type_seam.py takes 254 s alone and test_nails_751.py 131 s (#790); with nails in, 8 seeds
#: of #790's other changed files ran out of the runner's 6g (exit 137).
#: test_retail_stable_ids_626.py builds the full catalogue five times (185 s alone) and a seed
#: was killed the same way (#1358). test_retail_scale.py takes 176 s alone and 8 seeds at once
#: were killed at exit 137 on #1361; it leaves the list once the runner image starts one seed at
#: a time (#1051). test_catalog_brands_voice.py builds the 100k catalogue and takes over 5 min
#: alone; one seed peaks at 3.80 GiB and 8 seeds at once were killed at exit 137 twice on #1362
#: (seed 7251239); it leaves the list on the same terms (#1051). test_flat_projections_125.py
#: builds the ceiling catalogue in one test and 8 seeds at once were killed at exit 137 on #1362
#: (seed 3666123); it leaves the list on the same terms (#1051). test_carrot_computer_1376.py
#: peaks at 875 MB (95 s alone) and a seed was killed at exit 137 on #1378 (seed 3477589); the same
#: terms (#1051). test_grocery_50k_tier_376.py peaks at 1.38 GB and test_amish_oats_1380.py at
#: 868 MB, and a seed holding them was killed at exit 137 on #1381 (seed 150378); the same terms.
#: test_silver_chef_1380.py holds the same ceiling catalogue and index (864 MB, 93 s alone); the
#: same terms. test_cotton_plant_milk_1380.py holds them too; the same terms.
#: test_cola_brands_1462.py builds the same ceiling catalogue; the same terms.
OVER_BUDGET = [
    "tests/test_merge_pr.py",
    "tests/test_merge_pr_github_ci_348.py",
    "tests/test_merge_pr_local_ci_guard_366.py",
    "tests/test_merge_pr_red_log_453.py",
    "tests/test_type_seam.py",
    "tests/test_nails_751.py",
    "tests/test_retail_stable_ids_626.py",
    "tests/test_retail_scale.py",
    "tests/test_catalog_brands_voice.py",
    "tests/test_flat_projections_125.py",
    "tests/test_carrot_computer_1376.py",
    "tests/test_grocery_50k_tier_376.py",
    "tests/test_amish_oats_1380.py",
    "tests/test_silver_chef_1380.py",
    "tests/test_cotton_plant_milk_1380.py",
    "tests/test_cola_brands_1462.py",
    "tests/test_letter_case_499.py",
    "tests/test_catalog_titles.py",
]
LEFT_OUT = "shuffled pass: left out (over the seed budget): " + " ".join(OVER_BUDGET)
PYTEST = "uv run -q --locked pytest -p file_times --file-times-at=540" + "".join(
    f" --deselect {f}" for f in OVER_BUDGET
)

sys.path.insert(0, str(REPO / "scripts"))
import local_ci_jobs  # noqa: E402

#: A stand-in for the image's pass: it records its argv and environment, prints a seed's log and
#: then the pass's last line (or, given FAKE_LOG, a recorded run's whole output), and exits as told.
FAKE_PASS = """\
import json, os, sys
with open(os.environ["FAKE_RECORD"], "w") as f:
    json.dump({"argv": sys.argv[1:], "addopts": os.environ.get("PYTEST_ADDOPTS")}, f)
if os.environ.get("FAKE_LOG"):
    sys.stdout.write(open(os.environ["FAKE_LOG"]).read())
    sys.exit(int(os.environ["FAKE_RC"]))
print("== shuffled pass (agent-ops#1936), seed 2927495, 1 changed test file; reproduce:")
print("2 failed, 15 passed", file=sys.stderr)
print(os.environ["FAKE_LAST"])
sys.exit(int(os.environ["FAKE_RC"]))
"""
#: The #988 replay as it ran: main's step in the synth-ci runner image with agent-ops' pass at
#: /opt/shuffled-pass/ (docs/ci-sharding.md, "Replay of #988"); each file is the pass's output,
#: with the runner's checkout path in its `rootdir:` line replaced by `<checkout>`.
REPLAY = REPO / "tests" / "data" / "shuffled_replay_988"
HEAD_SHA = "391c047b3d0c78ab1ee3f7bed24d98c9dafe2f38"
SEEDS = [2927495 + i for i in range(8)]
TEST_FILE = "tests/test_retail_food_pantry_964.py"


def _job() -> dict:
    jobs = yaml.safe_load(CI.read_text())["jobs"]
    assert "shuffled" in jobs, "ci.yaml has no shuffled job"
    return jobs["shuffled"]


#: What GitHub sets on each kind of machine; a local run (merge_pr.sh --local-ci) has neither.
SELF_HOSTED = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "self-hosted"}
HOSTED = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted"}


def _run(
    tmp_path: Path, *, installed: bool, last: str = "", rc: int = 0, log: Path | None = None,
    machine: dict[str, str] = SELF_HOSTED,
):  # fmt: skip
    """-> (exit status, output, summary text, the pass's record or None)."""
    script = local_ci_jobs.emit("shuffled", _job(), BASE, HEAD)
    planted = tmp_path / "shuffled_pass.py"
    if installed:
        planted.write_text(FAKE_PASS)
    assert IMAGE_PASS in script
    # The planner by its path in this checkout: the step runs here in tmp_path, no git checkout,
    # so it prints the given base and no group, and the pass runs once as before.
    script = script.replace(IMAGE_PASS, str(planted)).replace(
        "python3 scripts/shuffled_groups.py ", f"python3 {REPO / 'scripts' / 'shuffled_groups.py'} "
    )
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    uv = bin_dir / "uv"
    uv.write_text('#!/bin/sh\necho "uv $*" >>"$FAKE_UV"\n')
    uv.chmod(0o755)
    summary, record = tmp_path / "summary.md", tmp_path / "record.json"
    env = {
        **{k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", *SELF_HOSTED)},
        **machine,
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "GITHUB_STEP_SUMMARY": str(summary),
        "FAKE_RECORD": str(record),
        "FAKE_UV": str(tmp_path / "uv.log"),
        "FAKE_LAST": last,
        "FAKE_RC": str(rc),
        "FAKE_LOG": str(log or ""),
    }
    done = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    text = summary.read_text() if summary.exists() else ""
    rec = json.loads(record.read_text()) if record.exists() else None
    return done.returncode, done.stdout + done.stderr, text, rec


def test_the_job_is_a_required_check_of_a_pull_request_and_of_merge_prs_dispatched_run():
    job = _job()
    assert job["if"] == (
        "github.event_name == 'pull_request' || "
        "(github.event_name == 'workflow_dispatch' && inputs.head != '')"
    )
    required = re.search(r"^REQUIRED_CI=\(([^)]*)\)", CONFIG.read_text(), re.MULTILINE)
    assert required and "shuffled" in required.group(1).split()
    checkout = next(s for s in job["steps"] if s.get("uses", "").startswith("actions/checkout"))
    assert checkout["with"]["fetch-depth"] == 0


def test_a_failing_seed_fails_the_job_and_the_summary_names_the_seed(tmp_path):
    last = (
        "shuffled pass: failure: shuffled order fails at seed 2927495 "
        "(1 test file; log has the command)"
    )
    status, out, summary, rec = _run(tmp_path, installed=True, last=last, rc=1)
    assert status == 1, out
    assert summary.splitlines() == [LEFT_OUT, last]
    assert "2 failed, 15 passed" in out and last in out
    assert rec["argv"] == ["--base", BASE, "--key", HEAD, "--pytest", PYTEST]
    # One process per seed: the local run's exported -n never reaches the pass.
    assert rec["addopts"] is None
    assert (tmp_path / "uv.log").read_text().split("\n")[0] == "uv sync --locked"


def test_a_green_pass_passes_and_the_summary_names_the_seeds(tmp_path):
    last = "shuffled pass: success: shuffled 1 test file, 8 seeds 2927495..2927502 ok (14s)"
    status, out, summary, _ = _run(tmp_path, installed=True, last=last, rc=0)
    assert status == 0, out
    assert summary.splitlines() == [LEFT_OUT, last]


def test_a_pass_that_errors_fails_the_job(tmp_path):
    last = "shuffled pass: error: shuffled seed 2927495: pytest exited 4"
    status, out, summary, _ = _run(tmp_path, installed=True, last=last, rc=2)
    assert status == 2, out
    assert summary.splitlines() == [LEFT_OUT, last]


@pytest.mark.parametrize(
    "machine", [SELF_HOSTED, {"GITHUB_ACTIONS": "true"}], ids=["self-hosted", "unnamed"]
)
def test_a_self_hosted_runner_without_the_pass_fails_and_says_what_to_do(tmp_path, machine):
    """Job 157054334116 (2026-12-21) ran no order on such a runner and read as green. A runner
    that does not say it is GitHub-hosted counts as ours."""
    status, out, summary, rec = _run(tmp_path, installed=False, machine=machine)
    assert status == 1, out
    for text in (out, summary):
        assert "shuffled pass: not installed on this runner" in text
        assert "no test order was checked" in text
        assert "sudo vm/ci_runner/install.sh" in text and "rerun this job" in text
        assert "not a fault in the pull request" in text
    assert "::error title=shuffled pass not installed::" in out
    assert rec is None and not (tmp_path / "uv.log").exists()


@pytest.mark.parametrize(
    ("machine", "name"),
    [(HOSTED, "a GitHub-hosted runner"), ({}, "a local run")],
    ids=["hosted", "local"],
)
def test_a_machine_that_never_has_the_pass_passes_and_is_named(tmp_path, machine, name):
    """A fork's pull request runs on a GitHub-hosted runner, and neither it nor a local run can
    install the pass: the job passes, and the log, the summary and a warning say nothing ran."""
    status, out, summary, rec = _run(tmp_path, installed=False, machine=machine)
    assert status == 0, out
    said = f"shuffled pass: NOT CHECKED: {name} has no pass, so no test order was checked"
    assert said in out and summary.startswith(said)
    assert "::warning title=shuffled pass not run::" in out
    assert "shuffled pass: success" not in out + summary
    assert rec is None and not (tmp_path / "uv.log").exists()


def test_the_pass_step_fails_when_the_plan_step_did_not_excuse_a_missing_pass(tmp_path):
    """The plan step alone judges the machine; the last step takes no missing pass on its own."""
    step = next(s for s in _job()["steps"] if "pass in shuffled orders" in s.get("name", ""))
    done = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step["run"].split("plan=")[0]],
        cwd=tmp_path, env={**os.environ, "SHUFFLED_PASS": str(tmp_path / "none.py")},
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    assert done.returncode == 1, done.stdout + done.stderr
    assert "shuffled pass: not installed on this runner" in done.stdout


def _sections(log: str) -> dict[int, str]:
    """-> each seed's part of a recorded pass's output, by seed."""
    parts = re.split(r"^== shuffled pass \(agent-ops#1936\), seed (\d+), ", log, flags=re.MULTILINE)
    return {int(seed): text for seed, text in zip(parts[1::2], parts[2::2], strict=True)}


def test_the_988_replay_fails_the_job_at_its_printed_seed(tmp_path):
    """#988's head against its base: the recorded pass fails seed 2927495, the first seed #988's
    head sha gives, on #988's one test file, and the step fails with that seed in the summary."""
    assert int(hashlib.sha256(HEAD_SHA.encode()).hexdigest()[:6], 16) == SEEDS[0]
    log = REPLAY / "head_391c047b3d0c.log"
    status, out, summary, _ = _run(tmp_path, installed=True, rc=1, log=log)
    assert status == 1, out
    assert summary.splitlines() == [
        LEFT_OUT,
        "shuffled pass: failure: shuffled order fails at seed 2927495 "
        "(1 test file; log has the command)",
    ]
    seeds = _sections(log.read_text())
    assert list(seeds) == [SEEDS[0]]
    # The recording's own command, not today's deselect list: a later change to ci.yaml's
    # over_budget list leaves this past run's output as it was.
    plugin = "-p no:cacheprovider -p ci_shuffle_plugin"
    assert f"{plugin} --shuffle-seed={SEEDS[0]} {TEST_FILE}" in seeds[SEEDS[0]]
    assert "2 failed, 15 passed" in seeds[SEEDS[0]]


def test_the_988_replay_passes_at_the_fix_on_the_same_seeds(tmp_path):
    """The same file and seeds at #1041's fix (b656498af): every seed passes all 17 tests, and
    the summary names the 8 seeds."""
    log = REPLAY / "fix_b656498af.log"
    status, out, summary, _ = _run(tmp_path, installed=True, rc=0, log=log)
    assert status == 0, out
    assert summary.splitlines() == [
        LEFT_OUT,
        "shuffled pass: success: shuffled 1 test file, 8 seeds 2927495..2927502 ok (111s)",
    ]
    seeds = _sections(log.read_text())
    assert list(seeds) == SEEDS
    for seed, text in seeds.items():
        assert f"--shuffle-seed={seed} {TEST_FILE}" in text
        assert re.search(r"^=+ 17 passed in ", text, re.MULTILINE), seed


def test_the_over_budget_merge_script_files_are_deselected_and_the_summary_names_them(tmp_path):
    """A seed gets 10 min and the cap stays ("Do not raise the timeout to go green",
    elastic/prism#15203) and holds every changed file of the seed at once; the test files that
    take over 1 min alone (four merge-script files and the type seam file) go to the pass's pytest
    as deselects until #1035 makes them fit, and the summary and the log say which."""
    last = "shuffled pass: success: shuffled 3 test files, 8 seeds 2927495..2927502 ok (40s)"
    status, out, summary, rec = _run(tmp_path, installed=True, last=last, rc=0)
    assert status == 0, out
    pytest = shlex.split(rec["argv"][rec["argv"].index("--pytest") + 1])
    deselected = [pytest[i + 1] for i, arg in enumerate(pytest) if arg == "--deselect"]
    assert deselected == OVER_BUDGET
    assert summary.splitlines()[0] == LEFT_OUT
    assert LEFT_OUT in out


#: The job's legs: a `shard` matrix, as the `tests` job's (agent-ops#3610's follow-up on #1051). The
#: pass fits one generator seed at a time in the runner's 4 CPU / 6 GB, so #1289's 4 groups took
#: 403 + 386 + 342 + 372 s back to back in the one job, 1506 s against its 25 min.
LEGS = [1, 2, 3, 4]
#: Records every call's argv, one JSON line each, prints FAKE_LAST and exits 0.
FAKE_PASS_CALLS = """\
import json, os, sys
with open(os.environ["FAKE_RECORD"], "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
print(os.environ["FAKE_LAST"])
"""
UV_RECORD = '#!/bin/sh\necho "uv $*" >>"$FAKE_UV"\n'


def _git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    return done.stdout.strip()


def _checkout(tmp_path: Path, count: int) -> tuple[Path, str, list[str]]:
    """A pull request adding ``count`` test files of 400 s each by the weights: one group each."""
    root = tmp_path / "checkout"
    (root / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    _git(root, "init", "-q", "-b", "main")
    files = [f"tests/test_pr_{i}.py" for i in range(1, count + 1)]
    (root / "tests/test_old.py").write_text("")
    (root / "scripts/ci_shard_weights.json").write_text(json.dumps({f: 400.0 for f in files}))
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "base")
    base = _git(root, "rev-parse", "HEAD")
    for f in files:
        (root / f).write_text("")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "pr")
    return root, base, files


def _run_leg(
    root: Path, base: str, tmp_path: Path, leg: int, *, planted_pass: str = FAKE_PASS_CALLS,
    uv_script: str = UV_RECORD, swaps: tuple[tuple[str, str], ...] = (),
    env_extra: dict | None = None,
):  # fmt: skip
    """-> (exit status, output, summary lines, each pass call's argv, the plan step's outputs):
    one leg of the matrix, as GitHub runs it, its `matrix.shard` and `strategy.job-total` set;
    ``swaps`` are (old, new) replacements in the emitted script."""
    job = _job()
    for step in job["steps"]:
        if "run" in step:
            step["run"] = (
                step["run"]
                .replace("${{ matrix.shard }}", str(leg))
                .replace("${{ strategy.job-total }}", str(len(LEGS)))
            )
    script = local_ci_jobs.emit("shuffled", job, base, HEAD)
    here = tmp_path / f"leg{leg}"
    (here / "bin").mkdir(parents=True)
    planted = here / "shuffled_pass.py"
    planted.write_text(planted_pass)
    script = script.replace(IMAGE_PASS, str(planted)).replace(
        "python3 scripts/shuffled_groups.py ", f"python3 {REPO / 'scripts' / 'shuffled_groups.py'} "
    )
    for old, new in swaps:
        script = script.replace(old, new)
    uv = here / "bin" / "uv"
    uv.write_text(uv_script)
    uv.chmod(0o755)
    summary, record, outputs = here / "summary.md", here / "record.jsonl", here / "outputs"
    env = {
        **{k: v for k, v in os.environ.items() if k != "PYTEST_ADDOPTS"},
        "PATH": f"{here / 'bin'}{os.pathsep}{os.environ['PATH']}",
        "GITHUB_STEP_SUMMARY": str(summary),
        "GITHUB_OUTPUT": str(outputs),
        "FAKE_RECORD": str(record),
        "FAKE_UV": str(here / "uv.log"),
        "FAKE_LAST": "shuffled pass: success: shuffled 1 test file, seed 1 ok (9s)",
        **(env_extra or {}),
    }
    done = subprocess.run(
        ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
        cwd=root, env=env, capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    calls = [json.loads(x) for x in record.read_text().splitlines()] if record.exists() else []
    lines = summary.read_text().splitlines() if summary.exists() else []
    out = outputs.read_text().splitlines() if outputs.exists() else []
    return done.returncode, done.stdout + done.stderr, lines, calls, out


def test_the_job_is_a_matrix_of_legs_and_a_leg_downloads_and_installs_only_with_a_group():
    """Each group runs in a job of its own, side by side on the runner's slots, each within
    the 25 min; the setup and the two builds' downloads wait on the plan step's say."""
    job = _job()
    assert job.get("name") == "shuffled (${{ matrix.shard }})"
    assert job.get("strategy", {}).get("matrix", {}).get("shard") == LEGS
    assert job["timeout-minutes"] == 25
    steps = job["steps"]
    plan = [i for i, s in enumerate(steps) if s.get("id") == "plan"]
    gated = [
        i
        for i, s in enumerate(steps)
        if s.get("uses", "").startswith(("astral-sh/setup-uv", "actions/download-artifact"))
    ]
    assert plan and len(gated) == 3
    assert all(steps[i].get("if") == "steps.plan.outputs.run == 'true'" for i in gated)
    assert plan[0] < min(gated)


@pytest.mark.parametrize("count", [2, 4, 6])
def test_each_group_runs_in_its_own_leg_and_each_changed_file_in_exactly_one_group(
    tmp_path, count
):
    """Group n goes to leg (n - 1) mod 4 + 1: #1289's 4 groups get a leg each; a leg past the
    plan's groups installs nothing and runs no test; more groups than legs share a leg, back to
    back, and still every changed file runs in exactly one group."""
    root, base, files = _checkout(tmp_path, count)
    ran: list[str] = []
    for leg in LEGS:
        status, out, lines, calls, outputs = _run_leg(root, base, tmp_path, leg)
        assert status == 0, out
        mine = [n for n in range(1, count + 1) if (n - 1) % len(LEGS) + 1 == leg]
        assert len(calls) == len(mine), out
        for argv in calls:
            pytest_cmd = shlex.split(argv[argv.index("--pytest") + 1])
            dropped = {pytest_cmd[i + 1] for i, a in enumerate(pytest_cmd) if a == "--deselect"}
            group = [f for f in files if f not in dropped]
            assert len(group) == 1, group
            ran += group
        assert outputs == [f"run={'true' if mine else 'false'}"], outputs
        if not mine:
            assert lines == [f"shuffled pass: leg {leg} of 4 has no group (the plan has {count})"]
            assert not (tmp_path / f"leg{leg}" / "uv.log").exists()
        else:
            assert [x for x in lines if x.startswith("shuffled pass: group ")] == [
                f"shuffled pass: group {n} of {count}, 1 test files (400 s by the weights; "
                f"the other groups' files deselected): tests/test_pr_{n}.py"
                for n in mine
            ]
    assert sorted(ran) == sorted(files), "each changed file runs in exactly one group"


#: A seed that hits the 10 min cap is killed, and a killed pytest prints no ``--durations``. On
#: #1289 the log ended ``shuffled seed 13591657 timed out after 10 min`` after a row of dots, and
#: no file was named (#1051's comment of 2026-11-28T00:27Z). ``tests/file_times.py`` tallies each
#: file's time and prints it before the cap; the step loads it through the pass's ``--pytest``.
TALLY = "time per test file:"
REPLAY_1289 = REPO / "tests" / "data" / "shuffled_1289" / "changed_test_files.json"
#: The replay, scaled down: a test file sleeps SCALE s for each of its weight's seconds, the
#: stand-in pass kills the seed after CAP_S (the image's 600 s), and the tally prints AT_S into
#: the run (the step's 540 s). #1289's first group (356 s by the weights) needs 10.7 s, its first
#: file, test_catalog_brands_voice.py (170.6 s), 5.1 s: the tally comes after that file, and the
#: kill comes over 1 s before the group's end, with 3.5 s to spare for pytest's start on a loaded
#: shard. With that file on OVER_BUDGET (#1362) the group's largest is
#: test_build_streams_by_type_952.py (166.4 s, 5.0 s), and the test names the largest by weight.
SCALE, CAP_S, AT_S = 0.03, 9.5, 6.0
#: The image's pass on its timeout path, cut to what this replay needs: it reads the change from
#: --base, runs the --pytest command on it once, kills it at FAKE_CAP_S, writes its output and
#: ends as the pass does. ``ci_shuffle_plugin`` is a planted stand-in that only takes the seed.
REPLAY_PASS = """\
import os, shlex, subprocess, sys, tempfile
args = sys.argv[1:]
base, pytest = args[args.index("--base") + 1], shlex.split(args[args.index("--pytest") + 1])
diff = ["git", "diff", "--name-only", "-M", "--diff-filter=AMR", base, "HEAD"]
names = subprocess.run(diff, capture_output=True, text=True, check=True).stdout.split()
files = sorted(f for f in names if f.startswith("tests/test_"))
seed = 13591657
plugin = ["-p", "no:cacheprovider", "-p", "ci_shuffle_plugin", f"--shuffle-seed={seed}"]
argv = [*pytest, *plugin, *files]
n = len(files)
print(f"== shuffled pass (agent-ops#1936), seed {seed}, {n} changed test files; reproduce:")
print("   " + shlex.join(argv), flush=True)
with tempfile.TemporaryFile(mode="w+", errors="replace") as buf:
    try:
        cap = float(os.environ["FAKE_CAP_S"])
        subprocess.run(argv, stdout=buf, stderr=subprocess.STDOUT, timeout=cap)
    except subprocess.TimeoutExpired:
        buf.seek(0)
        sys.stdout.write(buf.read())
        print(f"shuffled pass: error: shuffled seed {seed} timed out after 10 min")
        sys.exit(2)
    buf.seek(0)
    sys.stdout.write(buf.read())
print("shuffled pass: the replay's seed ended before its cap")
sys.exit(3)
"""
#: ``uv sync`` is recorded; ``uv run -q --locked pytest ...`` becomes this interpreter's pytest,
#: exec'd so the pass's kill reaches pytest itself.
UV_PYTEST = (
    '#!/bin/sh\necho "uv $*" >>"$FAKE_UV"\n[ "$1" = run ] || exit 0\nshift 3\n'
    'exec "$FAKE_PYTHON" -m "$@"\n'
)


def test_a_tally_lists_the_started_files_slowest_first_and_the_running_test():
    import file_times  # noqa: PLC0415  (tests/, on pythonpath)

    seconds = {"tests/test_a.py": 12.0, "tests/test_b.py": 170.6, "tests/test_c.py": 40.25}
    done = {"tests/test_a.py": 3, "tests/test_b.py": 1, "tests/test_c.py": 2}
    total = {"tests/test_a.py": 3, "tests/test_b.py": 4, "tests/test_c.py": 5, "tests/test_d.py": 2}
    lines = file_times.tally(
        seconds, done, total, ("tests/test_b.py::test_x[2]", 31.0), 541.2,
        label="at 540 s, before the seed cap", seed=13591657, top=2,
    )  # fmt: skip
    assert lines == [
        f"{TALLY} seed 13591657, at 540 s, before the seed cap, 3 of 4 files started, "
        "541 s since start, slowest first (#1051)",
        f"{TALLY}    170.6 s  1/4 tests  tests/test_b.py",
        f"{TALLY}     40.2 s  2/5 tests  tests/test_c.py",
        f"{TALLY}     12.0 s  in 1 more files",
        f"{TALLY} running now: tests/test_b.py::test_x[2], 31.0 s so far",
    ]


def _replay_checkout(tmp_path: Path) -> tuple[Path, str, dict[str, float]]:
    """#1289's merge as a throwaway repository: its 42 changed test files at their weights
    (``tests/data/shuffled_1289/``), each two tests that sleep in proportion to its weight."""
    weights = json.loads(REPLAY_1289.read_text())["weights"]
    root = tmp_path / "checkout"
    (root / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    _git(root, "init", "-q", "-b", "main")
    (root / "tests/test_old.py").write_text("")
    (root / "scripts/ci_shard_weights.json").write_text(json.dumps(weights))
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "base")
    base = _git(root, "rev-parse", "HEAD")
    for f, w in weights.items():
        (root / f).write_text(
            "import time\n\nimport pytest\n\n\n@pytest.mark.parametrize('half', [1, 2])\n"
            f"def test_half(half):\n    time.sleep({w * SCALE / 2:.3f})\n"
        )
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "#1289's changed test files")
    return root, base, weights


def test_the_1289_timeout_replay_names_the_files_that_used_the_time(tmp_path):
    """#1289's first leg, scaled down, through the job's step: the seed is killed at its cap
    with no end of run, and the log and the check's summary still name each started file of
    its group with its seconds, slowest first, and the test running at the tally."""
    root, base, weights = _replay_checkout(tmp_path)
    shims = tmp_path / "shims"
    shims.mkdir()
    (shims / "ci_shuffle_plugin.py").write_text(
        "def pytest_addoption(parser):\n    parser.addoption('--shuffle-seed', type=int)\n"
    )
    status, out, lines, _, _ = _run_leg(
        root, base, tmp_path, 1, planted_pass=REPLAY_PASS, uv_script=UV_PYTEST,
        swaps=(("--file-times-at=540", f"--file-times-at={AT_S}"),),
        env_extra={
            "FAKE_CAP_S": str(CAP_S),
            "FAKE_PYTHON": sys.executable,
            "PYTHONPATH": os.pathsep.join([str(REPO / "tests"), str(shims)]),
        },
    )  # fmt: skip
    assert status == 2, out
    last = "shuffled pass: error: shuffled seed 13591657 timed out after 10 min"
    group = next(x for x in lines if x.startswith("shuffled pass: group 1 of "))
    mine = group.rsplit(": ", 1)[1].split()
    assert mine and set(mine) <= set(weights)
    # Killed, so pytest never printed its own end, nor the tally's whole-run copy.
    assert "the whole run" not in out and not re.search(r"\d+ passed", out)
    tally = [x for x in out.splitlines() if x.startswith(TALLY)]
    assert tally, out
    # The kill leaves pytest's row of dots unended, so the pass's last line follows them in the
    # log; the summary has the line alone, then the log's last tally.
    assert any(x.endswith(last) and x != last for x in out.splitlines()), out
    assert lines[lines.index(last) + 1 :] == tally, "the summary carries the log's last tally"
    head, *rows = tally
    assert head.startswith(f"{TALLY} seed 13591657, at {AT_S:.0f} s, before the seed cap, ")
    running = [x for x in rows if " running now: " in x]
    matched = [re.fullmatch(rf"{TALLY} +([\d.]+) s  (\d+)/2 tests  (\S+)", x) for x in rows]
    files = [m for m in matched if m]
    assert len(files) + len(running) == len(rows), rows
    assert files and {m.group(3) for m in files} <= set(mine)
    started = re.search(r", (\d+) of (\d+) files started, ", head)
    assert started and started.groups() == (str(len(files)), str(len(mine))), head
    # #1289's largest file of the group ran whole before the tally and is named first.
    largest = max(mine, key=weights.__getitem__)
    assert len(files) >= 2 and files[0].group(2, 3) == ("2", largest)
    seconds = [float(m.group(1)) for m in files]
    assert seconds == sorted(seconds, reverse=True)
    assert sum(seconds) <= CAP_S
    assert len(running) == 1 and running[0].split("running now: ")[1].split("::")[0] in mine
