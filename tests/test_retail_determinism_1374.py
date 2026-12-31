"""``scripts/check_determinism.py --retail``: two retail builds are byte-identical (gen#1374).

The release and the catalogue load build retail at ``--skus ceiling``, and the check takes that
size. Here it runs at a small one, and a planted set order proves that it bites.
"""

from __future__ import annotations

import importlib.util
import json
import pickle
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from retail_templates import templates

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_determinism.py"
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
