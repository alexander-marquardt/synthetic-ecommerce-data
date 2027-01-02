"""``scripts/peak_memory.py`` states what a build used of its runner, killed or not (gen#1575)."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import peak_memory  # noqa: E402

LINE = re.compile(r"peak memory ([\d,]+) MiB of ([\d,]+) MiB(.*)")


def _run(code: str, summary: Path) -> tuple[int, int, str]:
    """The exit code, the peak in MiB and the rest of the line, for a Python command."""
    run = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "peak_memory.py"), sys.executable, "-c", code],
        capture_output=True, text=True, check=False, env={"GITHUB_STEP_SUMMARY": str(summary)},
    )  # fmt: skip
    found = LINE.fullmatch(run.stdout.strip())
    assert found, (run.stdout, run.stderr)
    assert found[0] in summary.read_text("utf-8")
    return run.returncode, int(found[1].replace(",", "")), found[3]


def test_the_peak_is_the_commands_own(tmp_path) -> None:
    code, small, rest = _run("pass", tmp_path / "small")
    assert (code, rest) == (0, "")
    code, large, rest = _run("held = b'x' * (200 << 20)", tmp_path / "large")
    assert (code, rest) == (0, "")
    assert 190 <= large - small <= 230, (small, large)


def test_a_failed_and_a_killed_command_keep_their_exit_codes(tmp_path) -> None:
    assert _run("raise SystemExit(7)", tmp_path / "failed")[::2] == (7, "")
    killed = _run("import os; os.kill(os.getpid(), 9)", tmp_path / "killed")
    assert killed[::2] == (137, ", killed by signal 9")


@pytest.mark.parametrize(("held", "want"), [("6442450944\n", 6144), ("max\n", None), (None, None)])
def test_the_limit_is_the_containers_or_else_the_machines(
    tmp_path, monkeypatch, held, want
) -> None:
    sizes = {"SC_PAGE_SIZE": 4096, "SC_PHYS_PAGES": 4 << 20}  # a machine of 16 GiB
    monkeypatch.setattr(peak_memory.os, "sysconf", sizes.__getitem__)
    monkeypatch.setattr(peak_memory, "CGROUP_LIMIT", tmp_path / "memory.max")
    if held is not None:
        (tmp_path / "memory.max").write_text(held, "ascii")
    assert peak_memory.limit_mib() == (want or 16384)


@pytest.mark.parametrize(("platform", "peak"), [("linux", 5 << 10), ("darwin", 5 << 20)])
def test_the_peak_is_read_in_the_platforms_unit(platform: str, peak: int) -> None:
    assert peak_memory.peak_mib(peak, platform) == 5


def test_no_command_is_a_usage_error(capsys) -> None:
    assert peak_memory.main([]) == 2
    assert "usage" in capsys.readouterr().err
