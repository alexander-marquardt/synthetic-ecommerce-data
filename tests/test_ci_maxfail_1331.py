"""A pull request's `tests` shard stops at its first failing test (#1331).

A shard went red only when its whole pytest run ended, about 12 min in, so fail-fast cancelled
siblings that had run as long: run 47147900446 freed 2.0 of 126.4 runner-min. On a
`pull_request` run the Tests step adds `--maxfail=1`; a push and a dispatched run keep the whole
run, so a red main lists every failure. docs/ci-sharding.md: "A pull request's shard stops at its
first failing test (#1331)".
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
WORKFLOW = REPO / ".github" / "workflows" / "ci.yaml"
CI = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
TESTS = CI["jobs"]["tests"]
STOP = "${{ github.event_name == 'pull_request' && '--maxfail=1' || '' }}"

sys.path.insert(0, str(REPO / "scripts"))
import ci_run_pytest  # noqa: E402  (scripts/ is not a package)


def _tests_step() -> dict:
    return next(s for s in TESTS["steps"] if s.get("name") == "Tests")


def _addopts_on(event: str) -> str:
    """The Tests step's pytest options with its event's expressions as GitHub evaluates them."""
    text: str = str(_tests_step()["env"]["PYTEST_ADDOPTS"])
    return text.replace(STOP, "--maxfail=1" if event == "pull_request" else "")


# --- the option and the event it is added on ----------------------------------------------------


def test_the_tests_step_adds_the_stop_at_the_first_failure_on_a_pull_request() -> None:
    assert STOP in _tests_step()["env"]["PYTEST_ADDOPTS"]
    assert "--maxfail=1" in _addopts_on("pull_request").split()


@pytest.mark.parametrize("event", ["push", "workflow_dispatch"])
def test_a_push_and_a_dispatched_run_keep_the_whole_run(event: str) -> None:
    assert "--maxfail" not in _addopts_on(event)


def test_no_other_place_in_the_tests_job_stops_a_run_early() -> None:
    """The one expression above is the only stop: a job-level option would stop main's runs too."""
    envs = [TESTS.get("env", {}), *(s.get("env", {}) for s in TESTS["steps"])]
    options = [str(v) for env in envs for v in env.values()]
    assert sum(o.count("--maxfail") for o in options) == 1, options
    assert not any(re.search(r"(^|\s)(-x|--exitfirst)(\s|$)", o) for o in options), options


# --- a run under the CI options stops at its failure and is not rerun ---------------------------

RED = "def test_red():\n    assert False\n"
SLOW = (
    "import time\nimport pytest\n\n\n"
    "@pytest.mark.parametrize('i', range(10))\ndef test_slow(i):\n    time.sleep(0.5)\n"
)


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX process groups only")
def test_a_failing_test_under_the_ci_options_ends_the_run_red_and_is_not_rerun(
    tmp_path: Path,
) -> None:
    (tmp_path / "test_a_red.py").write_text(RED, encoding="utf-8")
    (tmp_path / "test_b_slow.py").write_text(SLOW, encoding="utf-8")
    job_addopts = TESTS["env"]["PYTEST_ADDOPTS"]
    drop = ("PYTEST_ADDOPTS", "WORKER_PEAK_DIR", "PYTEST_XDIST_AUTO_NUM_WORKERS")
    env = {k: v for k, v in os.environ.items() if k not in drop}
    env |= {"PYTEST_ADDOPTS": f"{job_addopts} --maxfail=1", "PYTEST_XDIST_AUTO_NUM_WORKERS": "1"}
    done = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "ci_run_pytest.py"), "--reruns", "1", "--",
         sys.executable, "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider",
         "--rootdir", str(tmp_path), "test_a_red.py", "test_b_slow.py"],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    out = done.stdout + done.stderr
    assert done.returncode not in (0, ci_run_pytest.EXIT_INFRA), out
    assert "stopping after 1 failures" in out, out
    assert "infra" not in out, "a stop at the first failure was taken for a lost worker:\n" + out
    passed = re.search(r"(\d+) passed", out)
    assert not passed or int(passed.group(1)) < 10, "the slow file ran to its end:\n" + out


# --- the Tests step: a red first session skips the second --------------------------------------

#: Records each session's files; a session with a file named `red` in it is red.
RUNNER = """
import json, sys
files = sys.argv[sys.argv.index("--") + 5:]
with open("sessions", "a") as out:
    out.write(json.dumps(files) + "\\n")
sys.exit(1 if any("red" in f for f in files) else 0)
"""
WORKERS = "print('')\n"
#: A file whose name says `reader` reads a shared build; the wait makes the builds.
SPLIT = """
import sys
from pathlib import Path
if "--wait" in sys.argv:
    Path("waited").write_text("")
    sys.exit(0)
side = "reader" if sys.argv[1] == "--reads" else None
for f in sys.argv[2:]:
    if ("reader" in f) == (side == "reader"):
        print(f)
"""


def _run_tests_step(tmp_path: Path, files: list[str], addopts: str) -> tuple[int, list, str]:
    """Shard 1's Tests step on a runner whose plan holds ``files``: status, sessions, output."""
    for name, text in {
        "scripts/ci_run_pytest.py": RUNNER,
        "scripts/ci_shards.py": WORKERS,
        "scripts/ci_shared_builds.py": SPLIT,
    }.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    temp = tmp_path / "temp"
    (temp / "test-plans").mkdir(parents=True)
    (temp / "test-plans" / "test-plan-1.txt").write_text("shards=1\n" + "\n".join(files) + "\n")
    drop = ("GITHUB_", "GH_TOKEN", "RETAIL_", "SHARED_", "MODULE_", "TYPE_READS", "PYTEST_")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env |= {"RUNNER_TEMP": str(temp), "PYTEST_ADDOPTS": addopts, "GITHUB_RUN_ID": "7"}
    script = re.sub(r"\$\{\{.*?\}\}", "1", _tests_step()["run"])
    done = subprocess.run(
        ["bash", "-e", "-c", script], cwd=tmp_path, env=env, capture_output=True, text=True,
        timeout=60, check=False,
    )  # fmt: skip
    recorded = tmp_path / "sessions"
    lines = recorded.read_text().splitlines() if recorded.exists() else []
    sessions = [json.loads(ln) for ln in lines]
    return done.returncode, sessions, done.stdout + done.stderr


def test_a_red_first_session_skips_the_second_when_the_run_stops_at_its_first_failure(
    tmp_path: Path,
) -> None:
    status, sessions, out = _run_tests_step(
        tmp_path, ["tests/test_red.py", "tests/test_reader.py"], "-n auto --maxfail=1"
    )
    assert status == 1, out
    assert sessions == [["tests/test_red.py"]], out
    assert "did not run" in out, out


def test_a_red_first_session_runs_the_second_on_a_whole_run(tmp_path: Path) -> None:
    status, sessions, out = _run_tests_step(
        tmp_path, ["tests/test_red.py", "tests/test_reader.py"], "-n auto"
    )
    assert status == 1, out
    assert sessions == [["tests/test_red.py"], ["tests/test_reader.py"]], out


def test_a_green_first_session_runs_the_second_when_the_run_stops_at_its_first_failure(
    tmp_path: Path,
) -> None:
    status, sessions, out = _run_tests_step(
        tmp_path, ["tests/test_plain.py", "tests/test_reader.py"], "-n auto --maxfail=1"
    )
    assert status == 0, out
    assert sessions == [["tests/test_plain.py"], ["tests/test_reader.py"]], out
