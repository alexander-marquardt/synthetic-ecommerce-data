"""A CI shard gets three xdist workers only when three whole workers fit its container (#1318).

``scripts/ci_shards.py`` ``workers`` used to read each module's own peak alone. #1315's
``tests (8)`` ran 62 modules recorded at most 1,443 MB, got three workers, and the kernel killed
them at the 6 GB limit: a worker keeps what earlier modules left. The rule now adds what every
module leaves resident (``scripts/ci_module_residue.json``) to what the three running modules need,
and the deal fills a three-worker shard only as far as that fits. ``tests/fixtures/
shard_plan_1318.json`` holds the killed plan with its recorded figures. It runs nothing heavy.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import ci_shards  # noqa: E402  (scripts/ is not a package)

KILLED = json.loads((REPO / "tests/fixtures/shard_plan_1318.json").read_text(encoding="utf-8"))


def _cli(tmp_path: Path, files: list[str], peaks: dict, residue: dict | None) -> tuple[str, str]:
    """What ``--workers`` prints for ``files`` on a runner that caps at two: the count, and why."""
    (tmp_path / "peaks.json").write_text(json.dumps(peaks), encoding="utf-8")
    if residue is not None:
        (tmp_path / "residue.json").write_text(json.dumps(residue), encoding="utf-8")
    done = subprocess.run(
        [sys.executable, str(REPO / "scripts/ci_shards.py"), "--workers", *files,
         "--peaks", str(tmp_path / "peaks.json"), "--residue", str(tmp_path / "residue.json")],
        env={**os.environ, ci_shards.WORKERS_ENV: "2"},
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    return done.stdout.strip(), done.stderr


def test_the_plan_that_was_oom_killed_keeps_the_runners_two_workers(tmp_path: Path) -> None:
    files = list(KILLED["peaks"])
    assert len(files) == 62
    assert max(KILLED["peaks"].values()) <= ci_shards.HEAVY_MB, "the peaks alone refuse the plan"
    count, _ = _cli(tmp_path, files, KILLED["peaks"], KILLED["residue"])
    assert count == "", f"the killed plan still gets {count} workers"
