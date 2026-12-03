"""Each CI shard records what every test module leaves resident on its worker (#1318).

A worker keeps what earlier modules left, so over a long shard it grows past any one module's
peak: #1315's ``tests (8)`` ran 62 modules recorded at most 1,443 MB on three workers, one
finished at 2,480 MB, and the kernel killed workers at the 6 GB limit. ``tests/worker_peak.py``
measures each module's residue (its worker's ``VmRSS`` as the next module starts, less as it
started), a shard uploads every module's figure as ``module-residue-<N>``, and
``scripts/ci_shards.py --refresh-residue`` writes ``scripts/ci_module_residue.json``. It runs
nothing heavy.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import worker_peak

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "ci_shards.py"
CI = yaml.safe_load((REPO / ".github" / "workflows" / "ci.yaml").read_text(encoding="utf-8"))
TESTS = CI["jobs"]["tests"]
#: Where a shard's run writes its module residue, and the file its artifact uploads.
RESIDUE_OUT = "${{ runner.temp }}/module-residue-${{ matrix.shard }}*.json"  # both sessions (#1035)
#: A ``/proc/<pid>/status`` excerpt, in the form Linux writes it.
STATUS = "Name:\tpython\nVmPeak:\t 2602108 kB\nVmHWM:\t 2539520 kB\nVmRSS:\t 1271808 kB\n"
#: A module that keeps 64 MB resident after its test ends, and one that keeps nothing.
KEEPS = 'HELD = []\n\n\ndef test_keep():\n    HELD.append(b"x" * (64 * 1024 * 1024))\n'
LIGHT = "def test_one():\n    pass\n"


def test_the_residue_reads_resident_memory_not_the_high_water_mark() -> None:
    assert worker_peak.resident_mb(STATUS) == 1242
    assert worker_peak.peak_mb(STATUS) == 2480
    assert worker_peak.resident_mb("Name:\tpython\n") is None


@pytest.mark.skipif(not Path("/proc/self/status").exists(), reason="Linux /proc only")
def test_a_run_writes_each_modules_residue_where_module_residue_out_names(tmp_path: Path) -> None:
    (tmp_path / "conftest.py").write_text(
        "import worker_peak\n\n\ndef pytest_configure(config):\n"
        '    config.pluginmanager.register(worker_peak, "worker_peak")\n',
        encoding="utf-8",
    )
    (tmp_path / "test_keeps.py").write_text(KEEPS, encoding="utf-8")
    (tmp_path / "test_light.py").write_text(LIGHT, encoding="utf-8")
    out = tmp_path / "module-residue.json"
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "WORKER_PEAK_DIR")}
    env["PYTHONPATH"] = str(REPO / "tests")
    env["MODULE_RESIDUE_OUT"] = str(out)
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-o", "addopts=", "-p", "no:cacheprovider",
         "--rootdir", str(tmp_path), "-n", "1",
         "test_keeps.py", "test_light.py"],
        cwd=tmp_path, env=env, capture_output=True, text=True, timeout=120, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stdout + done.stderr
    assert out.exists(), done.stdout
    table = json.loads(out.read_text(encoding="utf-8"))
    assert sorted(table) == ["test_keeps.py", "test_light.py"]
    assert table["test_keeps.py"] >= 60, table
    assert table["test_light.py"] < 60, table


def test_the_refresh_keeps_each_modules_highest_residue(tmp_path: Path) -> None:
    one = tmp_path / "module-residue-3.json"
    two = tmp_path / "module-residue-8.json"
    one.write_text(json.dumps({"tests/test_a.py": 120, "tests/test_b.py": 0}), encoding="utf-8")
    two.write_text(json.dumps({"tests/test_a.py": 95, "tests/test_c.py": 310}), encoding="utf-8")
    out = tmp_path / "residue.json"
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--refresh-residue", str(one), str(two),
         "--residue", str(out)],
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    table = json.loads(out.read_text(encoding="utf-8"))
    assert table == {"tests/test_a.py": 120, "tests/test_b.py": 0, "tests/test_c.py": 310}


def test_the_tests_step_exports_where_the_residue_goes_before_the_run() -> None:
    run = next(s for s in TESTS["steps"] if s.get("name") == "Tests")["run"]
    line = 'export MODULE_RESIDUE_OUT="$RUNNER_TEMP/module-residue-${{ matrix.shard }}$suffix.json"'
    assert line in run
    assert run.index("MODULE_RESIDUE_OUT") < run.index("ci_run_pytest.py")
    assert worker_peak.MODULE_RESIDUE_OUT_ENV == "MODULE_RESIDUE_OUT"


def test_each_shard_uploads_its_module_residue() -> None:
    upload = [
        s for s in TESTS["steps"]
        if s.get("uses", "").startswith("actions/upload-artifact")
        and s["with"]["name"] == "module-residue-${{ matrix.shard }}"
    ]  # fmt: skip
    assert upload, "no shard uploads the module residue --refresh-residue reads"
    assert upload[0]["if"] == "always()"
    assert upload[0]["with"]["path"] == RESIDUE_OUT
