"""This repository runs elastic/prism's dependency-lines check as a standalone copy (#1440).

The copy is rendered by elastic/prism's ``scripts/sister_pr_quality.py write`` and committed as
is: ``.github/pr-quality/`` (the check's scripts, the ruled rule names, ``verify_pin.py`` and
``PIN.json``) and ``.github/workflows/pr-quality.yaml``. These tests hold what a change here
could break: the pin, the workflow's triggers and check name, the copy's own verdict on a pull
request that adds a dependency, ``--local-ci`` leaving the workflow to GitHub, and ruff leaving
the vendored scripts alone (a fix here would break the pin).
"""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
MIRROR = ROOT / ".github" / "pr-quality"
WORKFLOW = ROOT / ".github" / "workflows" / "pr-quality.yaml"
CHECK = MIRROR / ".github" / "scripts" / "pr_quality.py"


def test_the_vendored_copy_matches_its_pin() -> None:
    pin = MIRROR / "verify_pin.py"
    assert pin.is_file(), f"{pin.relative_to(ROOT)} is missing: the copy is not installed"
    done = subprocess.run(
        [sys.executable, str(pin)], cwd=ROOT, capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_check_runs_on_every_pull_request_and_every_push_to_main() -> None:
    assert WORKFLOW.is_file(), "the pr-quality workflow is missing"
    doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    on = doc[True] if True in doc else doc["on"]  # YAML 1.1 reads a bare `on` as True
    assert "pull_request" in on
    assert on["push"]["branches"] == ["main"]
    job = doc["jobs"]["check"]
    assert job["name"] == "quality / ${{ matrix.check }}"
    assert job["strategy"]["matrix"]["check"] == ["dependency-lines"]


def _git(tree: Path, *argv: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", *identity, *argv], cwd=tree, check=True, capture_output=True)


@pytest.mark.parametrize(
    ("body", "status"),
    [
        ("Adds a package.\n", 1),
        ("Dependency: leftpad — no-such-rule — it pads\n", 1),
        ("Dependency: leftpad — import-tool — it pads\n", 0),
    ],
    ids=["no-line", "unruled-name", "ruled-name"],
)
def test_an_added_dependency_needs_a_line_that_cites_a_ruled_name(
    tmp_path: Path, body: str, status: int
) -> None:
    assert CHECK.is_file(), "the check's script is missing"
    tree = tmp_path / "tree"
    tree.mkdir()
    manifest = tree / "pyproject.toml"
    _git(tree, "init", "-q")
    for commit, needs in (("base", "[]"), ("head", '["leftpad"]')):
        manifest.write_text(
            f'[project]\nname = "x"\nversion = "0"\ndependencies = {needs}\n', encoding="utf-8"
        )
        _git(tree, "add", "-A")
        _git(tree, "commit", "-q", "--no-verify", "-m", commit)
    body_file = tmp_path / "body.md"
    body_file.write_text(body, encoding="utf-8")
    argv = ["run", "dependency-lines", "--range", "HEAD~1..HEAD", "--pr-body-file", str(body_file)]
    done = subprocess.run(
        [sys.executable, str(CHECK), *argv], cwd=tree, capture_output=True, text=True, check=False
    )
    assert done.returncode == status, done.stdout + done.stderr
    assert "leftpad" in done.stdout + done.stderr


def test_merge_pr_local_ci_leaves_the_check_to_github() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    import local_ci_jobs

    assert WORKFLOW.name in local_ci_jobs.NOT_A_CHECK
    jobs = local_ci_jobs.load_jobs(ROOT / ".github" / "workflows")
    assert "check" not in jobs
    assert "lint" in jobs


def test_ruff_leaves_the_vendored_copy_alone() -> None:
    ruff = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["ruff"]
    assert ".github/pr-quality" in ruff.get("extend-exclude", [])
