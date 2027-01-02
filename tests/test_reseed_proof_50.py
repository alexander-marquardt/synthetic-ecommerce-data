"""The suite half of #50's planted proof: a moved seed shows each pin still typed by hand.

``scripts/reseed_proof.py`` moves the default seed in a scratch worktree, runs the one command a
regeneration runs and then the tests that read what it rewrote. A test that goes red there pins a
figure the fixture does not carry. The whole run builds three catalogs and runs the suite's catalog
readers, minutes; these tests hold its parts on fixed text:

* the seed moves on the one seed line of ``GeneratorConfig``, and a config without exactly one is
  refused rather than left unmoved (a run on the old seed would be green and prove nothing);
* the rebuild is the merge script's, so the proof restates what a regeneration restates;
* the red tests are read from pytest's summary, each id once.

The second half of the file holds ``scripts/check_determinism.py --retail`` (#1374): two retail
builds are byte-identical. The release and the catalogue load build retail at ``--skus ceiling``,
and the check takes that size. Here it runs at a small one, and a planted set order proves that it
bites.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import pickle
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from retail_templates import templates

REPO = Path(__file__).resolve().parents[1]
CONFIG = REPO / "src" / "synthetic_ecommerce_data" / "core" / "config.py"

sys.path.insert(0, str(REPO / "scripts"))
import reseed_proof  # noqa: E402  (scripts/ is not a package)

SNIPPET = '''class GeneratorConfig:
    """How much catalog to make."""

    #: Deterministic: the same seed produces the same catalog, byte for byte.
    seed: int = 41

    lines: int = 2600
'''


def test_the_seed_moves_by_one_on_its_one_line():
    text, seed = reseed_proof.reseed(SNIPPET)
    assert seed == 42
    assert "    seed: int = 42\n" in text
    assert text.replace("= 42", "= 41") == SNIPPET


def test_a_named_seed_replaces_the_default():
    text, seed = reseed_proof.reseed(SNIPPET, 7)
    assert (seed, "    seed: int = 7\n" in text) == (7, True)


@pytest.mark.parametrize(
    "text",
    [SNIPPET.replace("seed: int = 41", "seed = 41"), SNIPPET + "    seed: int = 41\n"],
    ids=["no seed line", "two seed lines"],
)
def test_a_config_without_exactly_one_seed_line_is_refused(text):
    with pytest.raises(reseed_proof.ProofError, match="seed line"):
        reseed_proof.reseed(text)


def test_the_committed_config_has_the_seed_line():
    text, seed = reseed_proof.reseed(CONFIG.read_text("utf-8"))
    assert text != CONFIG.read_text("utf-8")
    assert seed > 1


def test_the_rebuild_is_the_merge_scripts():
    config = (REPO / "scripts" / "merge_pr" / "config.sh").read_text("utf-8")
    tree = (REPO / "scripts" / "merge_pr" / "tree.sh").read_text("utf-8")
    arrays = {
        name: tuple(re.search(rf"^{name}=\((.*)\)$", config, re.MULTILINE)[1].split())
        for name in ("BUILDS_REBUILD", "PINS_REBUILD")
    }
    assert "ecom-generate build --out golden-catalog" in tree
    rebuild = reseed_proof.REBUILD
    assert rebuild == (
        ("ecom-generate", "build", "--out", "golden-catalog"),
        arrays["BUILDS_REBUILD"],
        arrays["PINS_REBUILD"],
    )


SUMMARY = """\
..F.....E..
=========================== short test summary info ============================
FAILED tests/test_catalog_golden.py::test_lines - AssertionError: assert 2611 == 2603
FAILED tests/test_sku_drawings.py::test_pinned[M6x1 x 10mm, handle-less] - assert False
ERROR tests/test_facet_control_rule.py::test_band - KeyError: 'band'
FAILED tests/test_catalog_golden.py::test_lines - AssertionError: assert 2611 == 2603
FAILED tests/test_whole_file.py
FAILED tests/test_price.py::test_band@test_price
FAILED tests/test_price.py::test_row[p50 (USD): threaded_rod]@test_price
==================== 3 failed, 400 passed, 1 error in 61.20s ====================
"""


def test_the_red_tests_are_read_from_the_summary_each_once():
    assert reseed_proof.red_tests(SUMMARY) == [
        "tests/test_catalog_golden.py::test_lines",
        "tests/test_sku_drawings.py::test_pinned[M6x1 x 10mm, handle-less]",
        "tests/test_facet_control_rule.py::test_band",
        "tests/test_whole_file.py",
        "tests/test_price.py::test_band",
        "tests/test_price.py::test_row[p50 (USD): threaded_rod]",
    ]


def test_a_green_run_has_no_red_test():
    assert reseed_proof.red_tests("....\n==== 4 passed in 1.00s ====\n") == []


def test_the_proof_judges_the_census_bands_at_the_default_seed_only():
    """The 2026-11-06 ruling on #50, option (b): a band row is a property of the default seed,
    so the proof deselects the tests marked ``default_seed_band`` and runs every other one."""
    argv = reseed_proof.pytest_argv(Path("/tree"), "4", ["tests/test_price.py"])
    end = argv.index("--")
    assert argv[end - 2 : end] == ["-m", "not default_seed_band"]
    assert argv[end + 1 :] == ["tests/test_price.py"]


#: The tests that hold a census band or floor on one draw of the default seed, each red on seed
#: 20260918 (``reseed_proof.py --seed 20260918``): the 2026-11-04T23:27 gate's Deliverables 1
#: and 2 on #50, with the brand share floor of ``test_catalog_brands_voice`` that went red since.
#: Multi-seed robustness of these rows is its own issue.
DEFAULT_SEED_BANDS = {
    "tests/test_price.py::test_every_price_row_is_within_its_band_or_pinned_at_the_default_size",
    "tests/test_price.py::test_scaling_every_price_breaks_every_p50_row",
    "tests/test_price.py::test_widening_or_narrowing_each_types_spread_breaks_its_spread_row",
    "tests/test_price.py::test_the_kit_p90_p10_is_in_band_at_100k",
    "tests/test_price.py::test_each_price_row_is_within_its_band_or_its_pin_holds_at_100k",
    "tests/test_set_screw_length_row_in_band_69b.py::test_a_set_screws_size_and_length_rows_are_both_in_band",
    "tests/test_declared_copy_roles_75.py::test_a_set_screw_reads_its_declared_period_for_the_fine_pitch_near_miss",
    "tests/test_pack_quantity.py::test_the_builds_median_pack_is_the_census_median",
    "tests/test_catalog_brands_voice.py::test_each_type_keeps_its_distinct_spec_floor_at_100k",
    "tests/test_catalog_brands_voice.py::test_no_brand_holds_a_tenth_of_100k_or_under_three_in_a_thousand",
}


def _marked(path: Path) -> set[str]:
    """The tests of ``path`` that carry ``@pytest.mark.default_seed_band``, read from its source."""
    tree = ast.parse(path.read_text("utf-8"))
    return {
        f"tests/{path.name}::{node.name}"
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and any(
            reseed_proof.DEFAULT_SEED_BAND in ast.unparse(decorator)
            for decorator in node.decorator_list
        )
    }


def test_the_tests_judged_at_the_default_seed_only_are_the_census_bands_and_floors():
    """A band row the proof leaves out is one the ruling names, and each one it names is out:
    a new mark is a reviewed change to this list, never a way to quiet a moved seed."""
    marked = set().union(*(_marked(path) for path in sorted((REPO / "tests").glob("test_*.py"))))
    assert marked == DEFAULT_SEED_BANDS


SCRIPT = REPO / "scripts" / "check_determinism.py"
RETAIL_FILES = ("flat.jsonl", "ground_truth.jsonl", "nested.jsonl", "report.json")

#: The retail build of the records in the file ``path``, with a set's order leaked into each
#: one's attribute list. Reading three authored records spares both builds the template load.
LEAKY_BUILD = """
import pickle, sys
from pathlib import Path
from synthetic_ecommerce_data.domains.retail import scale
real = scale.standard_document
def leaky(rec):
    doc = real(rec)
    entries = doc["attributes"]
    keys = {e["key"] for e in entries}
    doc["attributes"] = [e for key in keys for e in entries if e["key"] == key]
    return doc
scale.standard_document = leaky
records = pickle.loads(Path({path!r}).read_bytes())
scale.templates = lambda: records
scale.build = lambda *_: scale.Scaled(records, dict())
sys.exit(scale.main(sys.argv[1:]))
"""

#: A build that writes small files at once; its report holds the seconds and memory of its seed.
FAKE_BUILD = """
import json, os, sys
from pathlib import Path
args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
seed = int(os.environ["PYTHONHASHSEED"])
flat = Path(args["--flat"])
for path in (Path(args["--out"]), flat, flat.with_name("ground_truth.jsonl")):
    path.write_text(json.dumps([args["--skus"], args.get("--seed")]) + "\\n", encoding="utf-8")
report = {"seed": 0, "build_seconds": seed, "peak_rss_mb": seed}
"""
WRITE_REPORT = 'Path(args["--report"]).write_text(json.dumps(report), encoding="utf-8")\n'


def _module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_determinism", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(monkeypatch: pytest.MonkeyPatch, code: str, *args: str) -> int:
    module = _module()
    monkeypatch.setattr(module, "RETAIL_BUILD", code)
    exit_code: int = module.main(["--retail", *args])
    return exit_code


def _verdicts(out: str) -> dict[str, str]:
    rows = [line.split() for line in out.splitlines() if not line.startswith(("DET", "NOT"))]
    return {row[0]: row[1] for row in rows}


def test_two_small_retail_builds_are_byte_identical() -> None:
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--retail", "--skus", "300"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert _verdicts(done.stdout) == dict.fromkeys(RETAIL_FILES, "same")
    assert "DETERMINISTIC (--retail --skus 300): 4 files" in done.stdout


def test_a_set_order_in_a_records_attributes_is_reported(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    path = tmp_path / "records"
    path.write_bytes(pickle.dumps(templates()[:3]))
    code = LEAKY_BUILD.replace("{path!r}", repr(str(path)))
    assert _run(monkeypatch, code, "--skus", "1") == 1
    out = capsys.readouterr().out
    assert "NOT DETERMINISTIC (--retail --skus 1)" in out
    assert _verdicts(out)["nested.jsonl"] == "DIFFERS"


def test_the_seconds_and_memory_of_a_build_are_not_compared(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _run(monkeypatch, FAKE_BUILD + WRITE_REPORT) == 0
    assert "DETERMINISTIC (--retail --skus ceiling)" in capsys.readouterr().out


def test_any_other_report_figure_is_compared(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code = FAKE_BUILD + 'report["coverage"] = seed\n' + WRITE_REPORT
    assert _run(monkeypatch, code) == 1
    assert _verdicts(capsys.readouterr().out)["report.json"] == "DIFFERS"


def test_a_retail_build_that_writes_no_report_is_refused(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _run(monkeypatch, FAKE_BUILD) == 1
    assert "expected files missing" in capsys.readouterr().out


def test_the_size_and_the_seed_reach_both_builds(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    log = tmp_path / "seen"
    row = 'json.dumps([args["--skus"], args.get("--seed"), seed]) + "\\n"'
    note = f'open({str(log)!r}, "a").write({row})\n'
    assert _run(monkeypatch, FAKE_BUILD + WRITE_REPORT + note, "--skus", "7", "--seed", "3") == 0
    seen: list[Any] = sorted(json.loads(line) for line in log.read_text("utf-8").splitlines())
    assert seen == [["7", "3", 1], ["7", "3", 987]]


def test_a_failed_retail_build_stops_the_check(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(SystemExit, match="planted failure"):
        _run(monkeypatch, "import sys; sys.exit('planted failure')")


@pytest.mark.parametrize(
    "args",
    [["--retail", "--lines", "160"], ["--retail", "--images"], ["--skus", "300"]],
    ids=" ".join,
)
def test_an_option_of_the_other_build_is_refused(
    args: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    module = _module()
    # An option let through would build a whole catalog: these stop at once instead.
    monkeypatch.setattr(module, "RETAIL_BUILD", "import sys; sys.exit('built')")
    monkeypatch.setattr(module, "_sip_generate", lambda *_: sys.exit("built"))
    with pytest.raises(SystemExit) as stopped:
        module.main(args)
    assert stopped.value.code == 2
    assert "--retail" in capsys.readouterr().err.splitlines()[-1]
