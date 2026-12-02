"""The vendored vulnerability gate keeps rules (a) and (b) of elastic/prism#16291 (#1248).

(a) A high or critical advisory main already has fails nothing: main's run hands it to the
``file-advisories`` job, which files or updates one ``priority:1000`` issue per advisory.
(b) A pull request or a merge-queue entry fails only on a package version its merge base lacks.
A stale allowlist entry fails the daily scheduled run on main (elastic/prism#16875) and no push.

These run the vendored ``vuln_gate.py`` itself, on a hand-made finding and ``uv.lock``, so no
advisory database or GitHub API is asked. Docs: docs/vulnerability-gate.md.
"""

from __future__ import annotations

import datetime as dt
import importlib
import inspect
import sys
from pathlib import Path
from types import ModuleType

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".github" / "vuln-gate" / ".github" / "scripts"
WORKFLOW = ROOT / ".github" / "workflows" / "vuln-gate.yaml"
TODAY = dt.date(2026, 12, 1)
LOCK = '[[package]]\nname = "Requests"\nversion = "2.31.0"\n'


def _gate() -> ModuleType:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    return importlib.import_module("vuln_gate")


def _judges_against_a_merge_base(gate: ModuleType) -> None:
    # Asserted first, so a copy without rule (b) fails on an assertion, not an AttributeError.
    assert hasattr(gate, "MergeBase"), "the vendored gate has no merge-base judging"
    assert hasattr(gate, "lock_packages"), "the vendored gate cannot read a merge base's uv.lock"


def _high_advisory_on_requests(gate: ModuleType) -> object:
    return gate.Finding(
        ecosystem="python",
        package="requests",
        version="2.31.0",
        ids=("GHSA-0000-0000-0000",),
        severity="high",
        fix="2.32.0",
    )


def test_a_pr_fails_nothing_on_a_package_version_its_merge_base_already_has_1248() -> None:
    gate = _gate()
    _judges_against_a_merge_base(gate)
    base = gate.MergeBase(frozenset(gate.lock_packages(LOCK, where="base uv.lock")))
    verdict = gate.judge(
        [_high_advisory_on_requests(gate)], [], today=TODAY, issue_state=str, base=base
    )
    assert verdict.passed, verdict.failures


def test_a_pr_that_brings_in_a_high_advisory_fails_naming_it_1248() -> None:
    gate = _gate()
    _judges_against_a_merge_base(gate)
    base = gate.MergeBase(frozenset(gate.lock_packages("", where="no uv.lock at the base")))
    verdict = gate.judge(
        [_high_advisory_on_requests(gate)], [], today=TODAY, issue_state=str, base=base
    )
    assert not verdict.passed
    assert "GHSA-0000-0000-0000" in " ".join(verdict.failures)


def test_main_fails_nothing_and_hands_its_advisory_to_the_filing_job_1248() -> None:
    gate = _gate()
    assert "on_main" in inspect.signature(gate.judge).parameters, "the gate has no main mode"
    assert "priority:1000" in getattr(gate, "ISSUE_LABELS", ())
    finding = _high_advisory_on_requests(gate)
    verdict = gate.judge([finding], [], today=TODAY, issue_state=str, on_main=True)
    assert verdict.passed, verdict.failures
    assert verdict.on_main == [finding]


def test_the_filing_job_runs_on_main_only_and_alone_may_write_issues_1248() -> None:
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    assert "file-advisories" in jobs, "the vendored workflow has no file-advisories job"
    filer = jobs["file-advisories"]
    assert filer["needs"] == "vuln-gate"
    assert "github.ref == 'refs/heads/main'" in filer["if"]
    assert filer["permissions"]["issues"] == "write"
    assert jobs["vuln-gate"]["permissions"].get("issues") != "write"


def test_a_stale_entry_fails_main_only_on_the_daily_scheduled_run_1248() -> None:
    gate = _gate()
    assert "fail_expiring" in inspect.signature(gate.judge).parameters, "no scheduled-run mode"
    stale = gate.Entry("GHSA-0000-0000-0000", "requests", 1, TODAY - dt.timedelta(days=1))
    pushed = gate.judge([], [stale], today=TODAY, issue_state=str, on_main=True)
    assert pushed.passed, pushed.failures
    assert pushed.stale == [stale]
    scheduled = gate.judge(
        [], [stale], today=TODAY, issue_state=str, on_main=True, fail_expiring=True
    )
    assert not scheduled.passed
    assert "GHSA-0000-0000-0000" in " ".join(scheduled.failures)


def test_the_workflow_runs_daily_on_main_and_fails_expiring_entries_only_then_1248() -> None:
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    assert workflow["on"].get("schedule"), "the vendored workflow has no daily scheduled run"
    judge = next(
        step["run"]
        for step in workflow["jobs"]["vuln-gate"]["steps"]
        if step.get("name") == "Judge against the caller's allowlist"
    )
    assert '"${GITHUB_EVENT_NAME:-}" = schedule ]; then fail_expiring=(--fail-expiring)' in judge
