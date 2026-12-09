"""A pull request may add no type error the committed baseline does not list (#1181).

The required ``mypy`` job runs a pinned copy of core's ``pr_quality.py`` (``.github/pr-checks/``):
core is private, so this repository cannot call its reusable workflow. The runs below put a stand-in
``mypy`` on ``PATH`` (the dev group holds none, and the dependency allowlist only shrinks) that
reports each line holding ``BAD``; the real mypy runs in the job.
Docs: docs/type-and-mutant-gates.md.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
COPY = ROOT / ".github" / "pr-checks"
SCRIPT = COPY / ".github" / "scripts" / "pr_quality.py"
BASELINE = ".github/mypy-baseline.json"
NAMES = ("mypy", "mutants")

FAKE_MYPY = """#!{python}
import json, pathlib, sys
if "--version" in sys.argv:
    print("mypy {version} (compiled: yes)")
    sys.exit(0)
for path in sorted(pathlib.Path("src").rglob("*.py")):
    for number, line in enumerate(path.read_text().splitlines(), start=1):
        if "BAD" in line:
            print(json.dumps(dict(file=str(path), line=number, column=0, message="bad type",
                                  hint=None, code="misc", severity="error")))
"""


def _git(root: Path, *args: str) -> None:
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", *who, *args], cwd=root, check=True, capture_output=True)


class Tree:
    """A repository with one listed finding, and the copy's ``mypy`` check run on it."""

    def __init__(self, root: Path) -> None:
        assert SCRIPT.is_file(), "the tree holds no copy of core's pr_quality.py"
        self.root, bin_ = root / "repo", root / "bin"
        bin_.mkdir()
        (self.root / "src").mkdir(parents=True)
        self.env = {
            **os.environ,
            "PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}",
            "GITHUB_STEP_SUMMARY": "",
        }
        version = subprocess.run(
            [sys.executable, str(SCRIPT), "pin", "mypy"], check=True, capture_output=True, text=True
        ).stdout.strip()
        fake = bin_ / "mypy"
        fake.write_text(FAKE_MYPY.format(python=sys.executable, version=version))
        fake.chmod(0o755)
        _git(self.root, "init", "-q", "-b", "main")
        (self.root / "mypy.ini").write_text("[mypy]\n")
        self.write("a = 1  # BAD old\n")
        self.call("baseline", "mypy", "--baseline", BASELINE, "--path", "src")
        self.commit()
        _git(self.root, "tag", "base")

    def write(self, text: str) -> None:
        (self.root / "src" / "a.py").write_text(text)

    def commit(self) -> None:
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-q", "-m", "x")

    def call(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )

    def check(self) -> subprocess.CompletedProcess:
        return self.call(
            "run", "mypy", "--range", "base..HEAD", "--baseline", BASELINE, "--path", "src"
        )


def test_a_finding_the_baseline_lists_passes_wherever_its_line_moves(tmp_path: Path) -> None:
    tree = Tree(tmp_path)
    tree.write("new = 0\n\na = 1  # BAD old\n")
    tree.commit()
    done = tree.check()
    assert done.returncode == 0, done.stdout + done.stderr


def test_a_finding_the_baseline_does_not_list_fails(tmp_path: Path) -> None:
    tree = Tree(tmp_path)
    tree.write("a = 1  # BAD old\nb = 2  # BAD new\n")
    tree.commit()
    done = tree.check()
    assert done.returncode == 1, done.stdout + done.stderr
    assert "src/a.py" in done.stdout + done.stderr


def test_a_baseline_that_gains_an_entry_fails(tmp_path: Path) -> None:
    tree = Tree(tmp_path)
    tree.write("a = 1  # BAD old\nb = 2  # BAD new\n")
    tree.call("baseline", "mypy", "--baseline", BASELINE, "--path", "src")
    tree.commit()
    done = tree.check()
    assert done.returncode == 1, done.stdout + done.stderr


def _verify_pin():
    path = COPY / "verify_pin.py"
    assert path.is_file(), "the copy has no pin"
    spec = importlib.util.spec_from_file_location("verify_pin_1181", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_copy_matches_its_pin() -> None:
    module = _verify_pin()
    assert module.problems() == []
    pin = json.loads((COPY / "PIN.json").read_text(encoding="utf-8"))
    assert pin["source"] == "elastic/prism"
    assert set(module.FILES) < set(pin["sha256"])


def test_ruff_leaves_the_copied_files_alone() -> None:
    ruff = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["ruff"]
    excluded = ruff.get("extend-exclude", [])
    assert ".github/pr-checks/scripts" in excluded
    assert ".github/pr-checks/.github" in excluded


@pytest.mark.parametrize("name", NAMES)
def test_a_merge_needs_the_check_green(name: str) -> None:
    required = json.loads((ROOT / ".github" / "required-checks.json").read_text(encoding="utf-8"))
    assert name in required["required"]
    config = (ROOT / "scripts" / "merge_pr" / "config.sh").read_text(encoding="utf-8")
    line = next(row for row in config.splitlines() if row.startswith("REQUIRED_CI=("))
    assert name in line.removeprefix("REQUIRED_CI=(").rstrip(")").split()


def _job(name: str) -> dict:
    text = (ROOT / ".github" / "workflows" / "ci.yaml").read_text(encoding="utf-8")
    jobs = yaml.safe_load(text)["jobs"]
    assert name in jobs, f"ci.yaml has no {name} job"
    job: dict = jobs[name]
    return job


def test_the_mypy_job_checks_the_pin_then_runs_the_ratchet() -> None:
    runs = "\n".join(step.get("run", "") for step in _job("mypy")["steps"])
    order = [
        runs.find(needle)
        for needle in ("pr-checks/verify_pin.py", "pin mypy", "run mypy", f"--baseline {BASELINE}")
    ]
    assert -1 not in order and order == sorted(order), runs
    for path in ("src", "scripts", "tests"):
        assert f"--path {path}" in runs


def test_the_mutants_job_runs_the_gate_on_the_pull_request() -> None:
    runs = "\n".join(step.get("run", "") for step in _job("mutants")["steps"])
    assert "scripts/changed_line_mutants_gate.py" in runs
    for option in ("--base", "--head", "--pr"):
        assert option in runs
    assert _job("mutants")["permissions"] == {"contents": "read", "pull-requests": "read"}
