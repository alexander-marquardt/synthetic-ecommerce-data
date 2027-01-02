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

import pytest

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
    _, why = _cli(tmp_path, files, KILLED["peaks"], KILLED["residue"])
    assert f"over {ci_shards.SHARD_PEAK_MB} MB" in why


def _names(count: int) -> list[str]:
    return [f"tests/test_light_{i:02}.py" for i in range(count)]


def _count(files: list[str], peaks: dict, residue: dict, *spread: str) -> int | None:
    return ci_shards.workers(files, peaks, "2", residue, frozenset(spread))[0]


def test_the_estimate_is_every_residue_and_what_three_running_modules_need_past_theirs() -> None:
    files = _names(5)
    peaks = dict(zip(files, [1000, 900, 800, 700, 600], strict=True))
    residue = dict(zip(files, [10, 20, 400, 0, 30], strict=True))
    # 460 MB left behind; the three that need most past their own: 990, 880 and 700.
    assert ci_shards.three_workers_mb(files, peaks, residue, frozenset()) == 460 + 990 + 880 + 700


@pytest.mark.parametrize(("last", "count"), [(144, 3), (145, None)])
def test_three_workers_stop_at_the_container_less_its_margin(last: int, count: int | None) -> None:
    """Three modules need 1,000 MB and leave none; the rest leave 1,800 MB and ``last``."""
    running, rest = _names(3), [f"tests/test_rest_{i}.py" for i in range(6)]
    peaks = dict.fromkeys(running, 1000) | dict.fromkeys(rest, 300) | {"tests/test_last.py": last}
    residue = dict.fromkeys(running, 0) | dict.fromkeys(rest, 300) | {"tests/test_last.py": last}
    assert _count(list(peaks), peaks, residue) == count


def test_a_module_with_no_recorded_residue_counts_its_whole_peak() -> None:
    files = _names(6)
    peaks = dict.fromkeys(files, 900)
    residue = dict.fromkeys(files, 0)
    assert ci_shards.three_workers_mb(files, peaks, residue, frozenset()) == 2700
    del residue[files[0]]
    assert ci_shards.three_workers_mb(files, peaks, residue, frozenset()) == 3600
    assert _count(files, peaks, {}) is None, "5,400 MB of peaks with no residue got three workers"


def test_with_no_residue_table_a_long_shard_keeps_two_and_says_why(tmp_path: Path) -> None:
    files = _names(10)
    count, why = _cli(tmp_path, files, dict.fromkeys(files, 600), None)
    assert count == ""
    assert "can hold 6000 MB" in why
    assert "10 with no figure, counted at their peak" in why


def test_a_light_shard_that_leaves_little_still_gets_three(tmp_path: Path) -> None:
    files = _names(40)
    count, why = _cli(tmp_path, files, dict.fromkeys(files, 1000), dict.fromkeys(files, 5))
    assert count == "3"
    assert f"can hold {40 * 5 + 3 * 995} MB" in why


def test_a_module_with_no_recorded_peak_counts_as_just_heavy() -> None:
    files = _names(1)
    unmeasured = ci_shards.three_workers_mb(files, {}, {}, frozenset())
    assert unmeasured == ci_shards.UNMEASURED_MB


def test_a_residue_over_the_recorded_peak_counts_in_full() -> None:
    files = _names(1)
    mb = ci_shards.three_workers_mb(files, {files[0]: 300}, {files[0]: 700}, frozenset())
    assert mb == 700


def test_a_spread_file_leaves_its_residue_on_every_worker() -> None:
    files = _names(2)
    peaks, residue = dict.fromkeys(files, 1000), dict.fromkeys(files, 100)
    spread = frozenset(files[:1])
    assert ci_shards.three_workers_mb(files, peaks, residue, frozenset()) == 200 + 2 * 900
    assert ci_shards.three_workers_mb(files, peaks, residue, spread) == 400 + 3 * 900


def _deal(weights: dict, peaks: dict, residue: dict, count: int) -> list[list[str]]:
    return ci_shards.deal(
        sorted(weights), count, weights, split=frozenset(), peaks=peaks, spread=frozenset(),
        residue=residue,
    )  # fmt: skip


def test_the_deal_fills_a_three_worker_shard_only_while_three_whole_workers_fit() -> None:
    """Twelve modules leave 800 MB each and twelve leave none: the first go with the heavy one."""
    keeps = [f"tests/test_keeps_{i:02}.py" for i in range(12)]
    light = _names(12)
    heavy = "tests/test_heavy.py"
    weights = dict.fromkeys(keeps, 10.0) | dict.fromkeys(light, 90.0) | {heavy: 50.0}
    peaks = dict.fromkeys([*keeps, *light], 900) | {heavy: 2000}
    residue = dict.fromkeys(keeps, 800) | dict.fromkeys(light, 0)
    shards = _deal(weights, peaks, residue, 2)
    assert heavy in shards[0]
    assert ci_shards.three_workers_mb(shards[1], peaks, residue, frozenset()) <= 4944
    assert _count(shards[1], peaks, residue) == 3
    blind = _deal(weights, peaks, dict.fromkeys(weights, 0), 2)
    assert _count(blind[1], peaks, residue) is None, "control: the deal by peaks alone fits too"


def test_the_deal_counts_two_workers_on_a_shard_three_would_not_fit() -> None:
    """Every module leaves 1,000 MB, so no shard of two can run three workers and the heavy
    module earns no shard of its own: the seconds are dealt evenly."""
    files = _names(20)
    heavy = "tests/test_heavy.py"
    weights = dict.fromkeys([*files, heavy], 50.0)
    peaks = dict.fromkeys(files, 1200) | {heavy: 2000}
    residue = dict.fromkeys([*files, heavy], 1000)
    shards = _deal(weights, peaks, residue, 2)
    assert sorted(len(shard) for shard in shards) == [10, 11]


def test_mains_plan_ends_sooner_when_the_deal_knows_what_modules_leave() -> None:
    """The control is a deal that reads no residue: it gives a shard seconds for three workers,
    and the shard gets two."""
    files, weights = ci_shards.collected_test_files(), ci_shards.load_weights()
    peaks, residue = ci_shards.load_peaks(), ci_shards.load_peaks(ci_shards.MODULE_RESIDUE)
    spread = ci_shards.spread_files(files) | ci_shards.SPLIT_FILES

    def slowest(known: dict[str, int]) -> float:
        dealt = ci_shards.deal(files, 12, weights, peaks=peaks, spread=spread, residue=known)
        return max(
            sum(
                weights.get(name, ci_shards.DEFAULT_SECONDS)
                / (12 if name in ci_shards.SPLIT_FILES else 1)
                for name in shard
            )
            / (ci_shards.workers(shard, peaks, "2", residue, spread)[0] or 2)
            for shard in dealt
        )

    assert slowest(residue) < slowest(dict.fromkeys(files, 0))


def test_the_recorded_residue_is_one_figure_in_mb_per_collected_test_file() -> None:
    table = ci_shards.load_peaks(ci_shards.MODULE_RESIDUE)
    assert table, "no module has a recorded residue"
    assert all(mb >= 0 for mb in table.values())
    assert not set(table) - set(ci_shards.collected_test_files())
