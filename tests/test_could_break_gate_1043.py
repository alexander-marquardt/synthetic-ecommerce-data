"""CI refuses a PR body without a sound ``What this could break:`` line (#1043).

Slice 1 (#1324) put the line in ``.github/pull_request_template.md``. This slice holds a PR to
it: the required ``could-break`` job runs ``scripts/could_break_gate.py`` on the PR's live body
and is red when a PR opened from the cutoff (slice 1's merge, so no PR is held for a line its
template never asked for) has the line missing, empty, still the template's ``<...>``
placeholder, or a bare ``nothing`` / ``none`` / ``n/a`` without ``nothing outside <scope>`` and
why. The cases are agent-ops' ``vm/agent_ops_ci.could_break_problem`` ones (agent-ops#1943), in
``tests/fixtures/could_break_1043.json``.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "could_break_gate.py"
CI = ROOT / ".github" / "workflows" / "ci.yaml"
REQUIRED = ROOT / ".github" / "required-checks.json"
TEMPLATE = ROOT / ".github" / "pull_request_template.md"
CASES = json.loads((ROOT / "tests" / "fixtures" / "could_break_1043.json").read_text())["cases"]
BAD = [c for c in CASES if not c["ok"]]
SLICE_1_MERGED = "2026-12-03T13:54:42Z"  # #1324, the template's line
AFTER, BEFORE = "2026-12-05T09:00:00Z", "2026-12-01T09:00:00Z"
JOB = "could-break"


def _gate() -> ModuleType:
    assert SCRIPT.is_file(), f"{SCRIPT.relative_to(ROOT)} does not exist"
    spec = importlib.util.spec_from_file_location("could_break_gate_1043", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    assert SCRIPT.is_file(), f"{SCRIPT.relative_to(ROOT)} does not exist"
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env=env,
        timeout=60,
        check=False,
    )


def _jobs() -> dict:
    return yaml.safe_load(CI.read_text(encoding="utf-8"))["jobs"]


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_the_gate_reads_the_line_as_the_fixture_says(case: dict) -> None:
    problem = _gate().could_break_problem(case["body"])
    assert (problem is None) == case["ok"], problem
    if not case["ok"]:
        assert case["why"] in problem and "#1043" in problem


@pytest.mark.parametrize("case", BAD, ids=[c["name"] for c in BAD])
def test_a_pr_opened_from_the_cutoff_without_a_sound_line_is_refused(case: dict, tmp_path) -> None:
    body = tmp_path / "body.md"
    body.write_text(case["body"], encoding="utf-8")
    done = _run("--body-file", str(body), "--created", AFTER)
    assert done.returncode == 1, done.stdout + done.stderr
    assert case["why"] in done.stdout


def test_a_pr_opened_from_the_cutoff_with_the_line_passes(tmp_path) -> None:
    body = tmp_path / "body.md"
    named = next(c["body"] for c in CASES if c["name"] == "callers_named")
    body.write_text(named, encoding="utf-8")
    done = _run("--body-file", str(body), "--created", AFTER)
    assert done.returncode == 0, done.stdout + done.stderr


def test_a_pr_opened_before_the_cutoff_is_not_held_to_the_line(tmp_path) -> None:
    body = tmp_path / "body.md"
    body.write_text("Fixes #12\n", encoding="utf-8")
    done = _run("--body-file", str(body), "--created", BEFORE)
    assert done.returncode == 0, done.stdout + done.stderr
    assert "before" in done.stdout


def test_the_cutoff_is_not_before_the_template_asked_for_the_line() -> None:
    gate = _gate()
    assert gate.CUTOFF >= SLICE_1_MERGED
    assert gate.opened_from_cutoff(gate.CUTOFF) and not gate.opened_from_cutoff(BEFORE)


def test_a_body_opened_from_the_template_untouched_is_refused() -> None:
    problem = _gate().could_break_problem(TEMPLATE.read_text(encoding="utf-8"))
    assert problem is not None and "placeholder" in problem


def _fake_gh(tmp_path: Path, payload: str, status: int = 0) -> dict[str, str]:
    """A ``gh`` on PATH that prints ``payload`` and records its arguments."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    gh = bin_dir / "gh"
    gh.write_text(
        "#!/bin/sh\n"
        f'printf "%s\\n" "$*" >> "{tmp_path}/gh.args"\n'
        f"cat <<'JSON'\n{payload}\nJSON\n"
        f"exit {status}\n",
        encoding="utf-8",
    )
    gh.chmod(0o755)
    return {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}


def test_the_pr_is_read_live_from_gh_and_refused(tmp_path) -> None:
    payload = json.dumps({"body": "What this could break: nothing\n", "createdAt": AFTER})
    done = _run("--pr", "1400", env=_fake_gh(tmp_path, payload))
    assert done.returncode == 1, done.stdout + done.stderr
    assert "and why" in done.stdout
    assert (tmp_path / "gh.args").read_text().split() == [
        "pr",
        "view",
        "1400",
        "--json",
        "body,createdAt",
    ]


def test_the_pr_is_read_live_from_gh_and_passes(tmp_path) -> None:
    body = "What this could break: nothing outside docs/: no code reads them\n"
    payload = json.dumps({"body": body, "createdAt": AFTER})
    done = _run("--pr", "issue-1043-slice", env=_fake_gh(tmp_path, payload))
    assert done.returncode == 0, done.stdout + done.stderr


@pytest.mark.parametrize(
    "payload, status",
    [
        # A gh that exits non-zero is not read, even when it printed a sound PR.
        (json.dumps({"body": "What this could break: golden-catalog/", "createdAt": AFTER}), 1),
        ("not json", 0),
        (json.dumps({"body": "x"}), 0),
    ],
    ids=["gh failed", "not json", "no createdAt"],
)
def test_a_gh_that_does_not_answer_is_could_not_judge_never_a_pass(tmp_path, payload, status):
    done = _run("--pr", "1400", env=_fake_gh(tmp_path, payload, status))
    assert done.returncode == 3, done.stdout + done.stderr


def test_the_job_is_in_ci_and_reads_the_live_body_with_a_read_only_token() -> None:
    jobs = _jobs()
    assert JOB in jobs, f"ci.yaml has no {JOB} job"
    job = jobs[JOB]
    assert job["if"] == (
        "github.event_name == 'pull_request' ||"
        " (github.event_name == 'workflow_dispatch' && inputs.head != '')"
    )
    assert job["permissions"] == {"contents": "read", "pull-requests": "read"}
    step = next(s for s in job["steps"] if "could_break_gate" in s.get("run", ""))
    assert "python3 scripts/could_break_gate.py --pr " in " ".join(step["run"].split())
    assert step["env"]["GH_TOKEN"] == "${{ github.token }}"
    assert step["env"].get("PR_REF") == "${{ inputs.pr }}"


def test_the_job_is_a_required_check() -> None:
    assert JOB in json.loads(REQUIRED.read_text(encoding="utf-8"))["required"]


def test_the_local_ci_run_of_the_job_reads_the_pr_with_the_signed_in_gh() -> None:
    local = ROOT / "scripts" / "local_ci_jobs.py"
    spec = importlib.util.spec_from_file_location("local_ci_jobs_1043", local)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    jobs = _jobs()
    assert JOB in jobs, f"ci.yaml has no {JOB} job"
    script = module.emit(JOB, jobs[JOB], "BASESHA", "HEADSHA")
    assert "scripts/could_break_gate.py --pr" in script
    assert "export GH_TOKEN=''" in script
