"""A pull request's `tests` shard runs the test files the pull request changed first (#1331).

With `--maxfail=1` a shard goes red at its first failure, but a red test the pull request itself
touched ran wherever xdist's queue put it. The `test-plan` job now lists the pull request's
changed test files, and `tests/changed_first.py` moves their groups to the front of the queue.
Only the order changes, and only on a `pull_request` run. docs/ci-sharding.md: "A pull request's
changed test files run first (#1331)".
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

TESTS = Path(__file__).resolve().parent
REPO = TESTS.parent
JOBS = yaml.safe_load((REPO / ".github/workflows/ci.yaml").read_text(encoding="utf-8"))["jobs"]

# --- a real xdist run under the CI options -------------------------------------------------------

#: The repository's own conftest, loaded as a plugin of the child run.
CHILD_CONFTEST = f"""
import sys

sys.path[:0] = [{str(TESTS)!r}, {str(REPO / "scripts")!r}]
import importlib.util

_spec = importlib.util.spec_from_file_location("repo_conftest", {str(TESTS / "conftest.py")!r})
_repo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_repo)
pytest_configure = _repo.pytest_configure
pytest_collection_modifyitems = _repo.pytest_collection_modifyitems
"""
CHILD_TEST = """
import os
import pytest

XDIST_SPREAD = {spread}


@pytest.mark.parametrize("i", range({count}))
def test_it(i, request):
    with open("ran", "a") as out:
        out.write(request.node.nodeid.split("@")[0] + "\\n")
    assert "CHANGED_TESTS_FIRST" not in os.environ
"""
#: Each file's number of tests: xdist's own order is the most tests first.
COUNTS = {"test_a.py": 5, "test_b.py": 9, "test_c.py": 3, "test_d.py": 7, "test_e.py": 4}


def _ran(
    tmp_path: Path, changed: list[str] | None, spread: str = "", dist: str = "loadgroup"
) -> list[str]:
    """The tests one worker ran, in order, with ``changed`` as the pull request's files."""
    tmp_path.mkdir(exist_ok=True)
    (tmp_path / "conftest.py").write_text(CHILD_CONFTEST, encoding="utf-8")
    for name, count in COUNTS.items():
        text = CHILD_TEST.format(count=count, spread=name == spread)
        (tmp_path / name).write_text(text, encoding="utf-8")
    drop = ("PYTEST_", "CI_SHARD", "MODULE_", "TYPE_READS", "WORKER_PEAK", "CHANGED_TESTS")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    options = JOBS["tests"]["env"]["PYTEST_ADDOPTS"].replace("loadgroup", dist)
    env |= {"PYTEST_ADDOPTS": options, "PYTEST_XDIST_AUTO_NUM_WORKERS": "1"}
    if changed is not None:
        (tmp_path / "changed.txt").write_text("".join(f"{c}\n" for c in changed), encoding="utf-8")
        env["CHANGED_TESTS_FIRST"] = str(tmp_path / "changed.txt")
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider",
         "--rootdir", str(tmp_path), *COUNTS],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stdout + done.stderr
    return (tmp_path / "ran").read_text(encoding="utf-8").split()


def _files(ran: list[str]) -> list[str]:
    """The files in the order their first tests ran."""
    return list(dict.fromkeys(test.split("::")[0] for test in ran))


def test_the_changed_files_run_first_and_the_rest_keep_their_order(tmp_path: Path) -> None:
    today = _ran(tmp_path / "today", None)
    assert _files(today) == ["test_b.py", "test_d.py", "test_a.py", "test_e.py", "test_c.py"]
    first = _ran(tmp_path / "first", ["test_c.py", "tests/test_elsewhere.py", "test_e.py"])
    assert _files(first) == ["test_e.py", "test_c.py", "test_b.py", "test_d.py", "test_a.py"]
    assert len(first) == sum(COUNTS.values())
    assert sorted(first) == sorted(today), "the order changed which tests ran"


def test_a_changed_file_whose_tests_spread_runs_first_too(tmp_path: Path) -> None:
    ran = _ran(tmp_path, ["test_c.py"], spread="test_c.py")
    assert _files(ran)[0] == "test_c.py"
    assert {test.split("::")[0] for test in ran[:3]} == {"test_c.py"}
    assert len(ran) == sum(COUNTS.values())


def test_a_run_with_no_changed_file_keeps_xdist_s_order(tmp_path: Path) -> None:
    assert _files(_ran(tmp_path, []))[0] == "test_b.py"


def test_another_distribution_mode_keeps_xdist_s_scheduler(tmp_path: Path) -> None:
    assert _files(_ran(tmp_path, ["test_c.py"], dist="loadfile"))[0] == "test_b.py"


# --- the list of the pull request's changed test files -------------------------------------------


def _git(root: Path, *args: str) -> str:
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    return subprocess.run(
        ["git", "-C", str(root), *who, *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def _commit(root: Path, files: dict[str, str]) -> str:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "x")
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def change(tmp_path: Path) -> tuple[Path, str, str]:
    """A repository, main's tip and a branch's head, which both moved on from one commit."""
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    _commit(root, {"tests/test_old.py": "a", "tests/test_main.py": "a", "src/x.py": "a"})
    _git(root, "switch", "-q", "-c", "topic")
    edited = ("tests/test_old.py", "tests/test_new.py", "tests/helper.py", "src/x.py")
    head = _commit(root, dict.fromkeys(edited, "b"))
    _git(root, "switch", "-q", "main")
    return root, _commit(root, {"tests/test_main.py": "b"}), head


def _changed_tests(root: Path, base: str, head: str) -> list[str]:
    done = subprocess.run(
        [sys.executable, str(REPO / "scripts/ci_select.py"), "--changed-tests",
         "--root", str(root), "--base", base, "--head", head],
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    return done.stdout.split()


def test_the_list_is_the_test_files_the_branch_changed_or_added(change) -> None:
    root, base, head = change
    assert _changed_tests(root, base, head) == ["tests/test_new.py", "tests/test_old.py"]


def test_a_range_git_cannot_read_lists_nothing(change) -> None:
    root, _, head = change
    assert _changed_tests(root, "0" * 40, head) == []


# --- the workflow: made by the plan job on a pull request, read by every shard -------------------


def _bash(script: str, cwd: Path, env: dict[str, str]) -> None:
    drop = ("GITHUB_", "GH_TOKEN", "RUNNER_", "RETAIL_", "SHARED_", "MODULE_", "TYPE_READS",
            "PYTEST_", "CHANGED_TESTS", "CI_SHARD")  # fmt: skip
    kept = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    done = subprocess.run(
        ["bash", "-e", "-c", script], cwd=cwd, env=kept | env, capture_output=True, text=True,
        timeout=60, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stdout + done.stderr


@pytest.mark.parametrize(
    ("event", "made"), [("pull_request", True), ("push", False), ("workflow_dispatch", False)]
)
def test_only_a_pull_request_s_plan_job_lists_the_changed_files(
    tmp_path: Path, event: str, made: bool
) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/ci_shards.py").write_text(
        "import sys\nfrom pathlib import Path\n"
        "Path(sys.argv[sys.argv.index('--plans-out') + 1]).mkdir()\n"
    )
    (tmp_path / "scripts/ci_select.py").write_text("import sys\nprint(*sys.argv[1:])\n")
    step = next(s for s in JOBS["test-plan"]["steps"] if "--plans-out" in s.get("run", ""))
    script = re.sub(
        r"\$\{\{ github.event.pull_request.(\w+).sha.*?\}\}", r"the-\1", str(step["run"])
    )
    _bash(script, tmp_path, {"RUNNER_TEMP": str(tmp_path), "GITHUB_EVENT_NAME": event})
    listed = tmp_path / "test-plans" / "changed-tests.txt"
    assert listed.exists() is made
    if made:
        assert listed.read_text() == "--changed-tests --base the-base --head the-head\n"


@pytest.mark.parametrize("listed", [True, False])
def test_both_sessions_of_a_shard_read_the_list_when_the_plan_job_made_one(
    tmp_path: Path, listed: bool
) -> None:
    """A changed file that reads a shared build stays in the second session, first there."""
    for name, text in {
        "scripts/ci_run_pytest.py": (
            "import os, sys\nwith open('sessions', 'a') as out:\n"
            "    print(os.environ.get('CHANGED_TESTS_FIRST'), sys.argv[-1], file=out)\n"
        ),
        "scripts/ci_shards.py": "print('')\n",
        "scripts/ci_shared_builds.py": (
            "import sys\nprint({'--free': 'tests/test_free.py', '--reads': 'tests/test_reads.py'}"
            ".get(sys.argv[1], ''))\n"
        ),
    }.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text(text)
    plans = tmp_path / "test-plans"
    plans.mkdir()
    (plans / "test-plan-1.txt").write_text("shards=1\ntests/test_free.py\ntests/test_reads.py\n")
    if listed:
        (plans / "changed-tests.txt").write_text("tests/test_reads.py\n")
    step = next(s for s in JOBS["tests"]["steps"] if s.get("name") == "Tests")
    script = re.sub(r"\$\{\{.*?\}\}", "1", str(step["run"]))
    _bash(script, tmp_path, {"RUNNER_TEMP": str(tmp_path), "GITHUB_RUN_ID": "7"})
    named = str(plans / "changed-tests.txt") if listed else None
    assert (tmp_path / "sessions").read_text().splitlines() == [
        f"{named} tests/test_free.py",
        f"{named} tests/test_reads.py",
    ]
