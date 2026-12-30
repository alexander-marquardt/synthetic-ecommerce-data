"""A pull request whose tests let a mutant of its added lines live fails ``mutants`` (#1181).

``scripts/changed_line_mutants_gate.py`` plans the mutants with the pinned copy of core's
``changed_line_mutants.py`` and runs them with the vendored ``mutant_run.py``. Each case here is a
small repository with one added function. Docs: docs/type-and-mutant-gates.md.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "changed_line_mutants_gate.py"

WIDGET = "def big(n):\n    return n > 10\n"
KILLS = (
    "from scripts.widget import big\n\n\ndef test_big():\n"
    "    assert big(11) is True\n    assert big(10) is False\n"
)
# It runs the line and asserts nothing the mutants change.
LETS_LIVE = "from scripts.widget import big\n\n\ndef test_big():\n    big(11)\n"


def _gate():
    assert GATE.is_file(), "there is no scripts/changed_line_mutants_gate.py"
    spec = importlib.util.spec_from_file_location("changed_line_mutants_gate", GATE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _git(root: Path, *args: str) -> str:
    who = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null"]
    done = subprocess.run(
        ["git", *who, *args], cwd=root, check=True, capture_output=True, text=True
    )
    return done.stdout.strip()


def _write(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _commit(root: Path, files: dict[str, str]) -> str:
    _write(root, files)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "x")
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    _commit(
        root,
        {
            "scripts/__init__.py": "",
            "README.md": "x\n",
            ".gitignore": "__pycache__/\n",
            "conftest.py": "",
        },
    )
    _git(root, "tag", "base")
    return root


def _run(root: Path, capsys, *extra: str) -> tuple[int, str]:
    status = _gate().main(["--root", str(root), "--base", "base", *extra])
    return status, capsys.readouterr().out


def _ids(out: str) -> list[str]:
    return re.findall(r"^SURVIVED ([0-9a-f]{8}) ", out, re.M)


def test_a_mutant_a_covering_test_lets_live_fails(repo: Path, capsys) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": LETS_LIVE})
    status, out = _run(repo, capsys)
    assert status == 1, out
    assert "scripts/widget.py:2 `>` -> `<=` in `return n > 10`" in out
    assert (repo / "scripts/widget.py").read_text() == WIDGET


def test_a_change_whose_mutants_are_all_killed_passes(repo: Path, capsys) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": KILLS})
    status, out = _run(repo, capsys)
    assert status == 0, out
    assert _ids(out) == []
    assert re.search(r"^mutants: PASS: 3 run, 3 killed", out, re.M), out


def test_a_change_with_nothing_to_mutate_passes(repo: Path, capsys) -> None:
    _commit(repo, {"README.md": "y\n"})
    status, out = _run(repo, capsys)
    assert status == 0, out
    assert "PASS: 0 run" in out


def test_a_module_no_test_names_is_listed_as_not_run(repo: Path, capsys) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_other.py": "def test_x():\n    pass\n"})
    status, out = _run(repo, capsys)
    assert status == 0, out
    assert "NOT RUN scripts/widget.py: 3 mutants, no test" in out


def test_a_failing_baseline_fails(repo: Path, capsys) -> None:
    red = "from scripts.widget import big\n\n\ndef test_big():\n    assert big(1)\n"
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": red})
    status, out = _run(repo, capsys)
    assert status == 1, out
    assert "FAILED scripts/widget.py" in out


def test_tests_that_all_skip_judge_nothing_and_fail_nothing(repo: Path, capsys) -> None:
    skip = "import pytest\n\npytest.skip('widget: no', allow_module_level=True)\n"
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": skip})
    status, out = _run(repo, capsys)
    assert status == 0, out
    assert "NOT JUDGED scripts/widget.py:2" in out


def test_a_runner_that_crashes_fails(repo: Path, capsys, monkeypatch, tmp_path: Path) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": KILLS})
    broken = tmp_path / "runner.py"
    broken.write_text("raise SystemExit(3)\n")
    gate = _gate()
    monkeypatch.setattr(gate, "RUNNER", broken)
    assert gate.main(["--root", str(repo), "--base", "base"]) == 1
    assert "exit 3" in capsys.readouterr().out


def test_past_the_time_cap_the_runner_is_stopped_and_the_rest_are_not_judged(
    repo: Path, capsys, monkeypatch, tmp_path: Path
) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": KILLS})
    slow = tmp_path / "runner.py"
    slow.write_text("import time\nprint('KILLED m001: x', flush=True)\ntime.sleep(60)\n")
    gate = _gate()
    monkeypatch.setattr(gate, "RUNNER", slow)
    monkeypatch.setattr(gate, "CAP_SECS", 3)
    assert gate.main(["--root", str(repo), "--base", "base"]) == 0
    out = capsys.readouterr().out
    assert "3 run, 1 killed" in out and out.count("NOT JUDGED scripts/widget.py:2") == 2


def test_a_survivor_is_only_listed_when_a_covering_test_was_left_out(repo: Path, capsys) -> None:
    # In two pieces: a test file that holds the name whole is itself one the gate leaves out.
    reads = "from scripts.widget import big  # reads build_" + "derived\n"
    _commit(
        repo,
        {
            "scripts/widget.py": WIDGET,
            "tests/test_widget.py": LETS_LIVE,
            "tests/test_widget_built.py": reads,
        },
    )
    status, out = _run(repo, capsys)
    assert status == 0, out
    assert "LISTED" in out and "survived; 1 covering test" in out


def test_the_tests_one_mutant_runs_stay_within_the_set_cap(repo: Path, capsys) -> None:
    _commit(
        repo,
        {
            "scripts/widget.py": WIDGET,
            "tests/test_widget.py": LETS_LIVE,
            "tests/test_widget_slow.py": KILLS,
            "scripts/ci_shard_weights.json": json.dumps(
                {"tests/test_widget.py": 1.0, "tests/test_widget_slow.py": 500.0}
            ),
        },
    )
    status, out = _run(repo, capsys)
    assert status == 0, out
    assert "LISTED" in out, "the slow file was left out, so the survivors hold nothing"


def test_mutants_past_the_budget_are_listed_as_not_run(repo: Path, capsys) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": KILLS})
    status, out = _run(repo, capsys, "--budget", "17")  # a set of 8 s: its baseline and one mutant
    assert status == 0, out
    assert "PASS: 1 run, 1 killed" in out
    assert "NOT RUN scripts/widget.py: 2 mutants, past the 17 s budget" in out


@pytest.mark.parametrize("budget, run", [("17", 1), ("48", 4), ("64", 6)])
def test_a_file_s_runs_are_taken_from_the_budget_of_the_next(
    repo: Path, capsys, budget: str, run: int
) -> None:
    both = KILLS + KILLS.replace("widget", "wring").replace("big", "wide")
    files = {"scripts/widget.py": WIDGET, "scripts/wring.py": WIDGET.replace("big", "wide")}
    _commit(repo, {**files, "tests/test_widget.py": both})
    status, out = _run(repo, capsys, "--budget", budget)  # 8 s a run, and 3 mutants a file
    assert status == 0, out
    assert f"PASS: {run} run, {run} killed" in out
    assert out.count("NOT RUN") == (run < 6) + (run < 3)


def test_in_a_drawing_file_a_number_or_a_sum_is_not_mutated(repo: Path, capsys) -> None:
    drawing = "def draw(n):\n    x = n + 4\n    return x\n"
    _commit(
        repo,
        {"src/kit_pen.py": drawing, "tests/test_pen.py": "# kit_pen\ndef test_pen():\n    pass\n"},
    )
    _, out = _run(repo, capsys)
    assert "FAIL: 1 run" in out
    assert "`4`" not in out and "`+`" not in out and "`return` value" in out
    _commit(repo, {"scripts/kit_pen.py": drawing})
    _, out = _run(repo, capsys)
    assert "`4` -> `5`" in out and "`+` -> `-`" in out


def test_the_mutants_left_out_are_printed_for_each_file_and_counted(repo: Path, capsys) -> None:
    files = {"src/kit_pen.py": "def draw(n):\n    return n + 4\n", "src/kit_step.py": "STEP = 5\n"}
    names = "# kit_pen, kit_step\ndef test_pen():\n    pass\n"
    _commit(repo, {**files, "tests/test_pen.py": names})
    status, out = _run(repo, capsys)
    assert status == 1, out
    lines = out.splitlines()
    assert "LEFT OUT src/kit_pen.py: 2 number and sign mutants" in lines
    assert "LEFT OUT src/kit_step.py: 1 number and sign mutants" in lines
    assert lines[-1] == "mutants: FAIL: 1 run, 0 killed, 1 survived, 3 left out"


def test_a_passing_run_counts_the_mutants_left_out(repo: Path, capsys) -> None:
    _commit(repo, {"src/kit_step.py": "STEP = 5\n"})
    status, out = _run(repo, capsys)
    assert status == 0, out
    lines = out.splitlines()
    assert "LEFT OUT src/kit_step.py: 1 number and sign mutants" in lines
    assert lines[-1] == "mutants: PASS: 0 run, 0 killed, 0 survived, 1 left out"


def test_a_number_in_a_module_under_src_that_draws_nothing_is_mutated(repo: Path) -> None:
    names = "# step, toolkit_step\ndef test_step():\n    pass\n"
    files = {"src/step.py": "STEP = 5\n", "src/toolkit_step.py": "STEP = 5\n"}
    _commit(repo, {**files, "tests/test_step.py": names})
    mutants, not_run, left_out = _gate().plan(repo, "base", 600.0)
    assert [(m.path, m.mutation.description) for m in mutants] == [
        ("src/step.py", "`5` -> `6`"),
        ("src/toolkit_step.py", "`5` -> `6`"),
    ]
    assert not_run == [] and left_out == {}


def test_each_drawing_pattern_names_a_file_under_src() -> None:
    gate = _gate()
    under_src = [path.relative_to(ROOT) for path in sorted((ROOT / "src").rglob("*.py"))]
    unused = [one for one in gate.DRAWINGS if not any(path.match(one) for path in under_src)]
    assert unused == [], "DRAWINGS names no file by these"


def test_each_judged_kit_is_a_file_the_drawing_patterns_would_leave_out() -> None:
    gate = _gate()
    under_src = [path.relative_to(ROOT) for path in sorted((ROOT / "src").rglob("*.py"))]
    drawn = [path for path in under_src if any(path.match(one) for one in gate.DRAWINGS)]
    unused = [one for one in gate.JUDGED_KITS if not any(path.match(one) for path in drawn)]
    assert unused == [], "JUDGED_KITS holds back no file by these"


@pytest.mark.parametrize(
    "name, draws",
    [
        ("kit.py", True),
        ("kit_punnet.py", True),
        ("kit_plain_goods.py", True),  # draws exactly the record's count
        ("bag_light.py", True),
        ("paper_light.py", True),
        ("wood_finish.py", True),
        ("diy_brand_styles.py", True),
        ("sku_prices.py", False),
        ("pack_copies.py", False),
        ("fold_variants.py", False),
        ("kitchen_appliance_rows.py", False),
        ("type_specs/card_holder.py", False),
        ("kit_accessories.py", False),
        ("kit_beer.py", False),
        ("kit_books.py", False),
        ("kit_bread.py", False),
        ("kit_carrot.py", False),
        ("kit_chocolate.py", False),
        ("kit_cleaning.py", False),
        ("kit_cups.py", False),
        ("kit_dairy.py", False),
        ("kit_drills.py", False),
        ("kit_drinks.py", False),
        ("kit_flowers.py", False),
        ("kit_furniture.py", False),
        ("kit_health_care.py", False),
        ("kit_home.py", False),
        ("kit_household.py", False),
        ("kit_jewellery.py", False),
        ("kit_lowerbody.py", False),
        ("kit_luggage.py", False),
        ("kit_more.py", False),
        ("kit_office.py", False),
        ("kit_outdoor.py", False),
        ("kit_outdoor_winter.py", False),
        ("kit_pile_look.py", False),
        ("kit_produce.py", False),
        ("kit_seating.py", False),
        ("kit_sewing_notions.py", False),
        ("kit_soft_drinks.py", False),
        ("kit_sports.py", False),
        ("kit_suit_sets.py", False),
        ("kit_tableware.py", False),
        ("kit_toy_parts.py", False),
        ("kit_toys.py", False),
        ("kit_toys_craft.py", False),
        ("../industrial/product_types/hand_tools/kit_assortment.py", False),
    ],
)
def test_a_module_that_holds_more_than_a_drawing_is_no_drawing(name: str, draws: bool) -> None:
    path = os.path.normpath(f"src/synthetic_ecommerce_data/domains/retail/{name}")
    assert (ROOT / path).is_file()
    assert _gate().is_drawing(path) is draws


def test_a_run_that_leaves_nothing_out_says_zero(repo: Path, capsys) -> None:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": KILLS})
    _, out = _run(repo, capsys)
    assert "LEFT OUT" not in out
    assert out.splitlines()[-1] == "mutants: PASS: 3 run, 3 killed, 0 survived, 0 left out"


def _fake_gh(tmp_path: Path, monkeypatch, body: str, status: int = 0) -> None:
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    gh = bin_ / "gh"
    gh.write_text(
        f"#!{sys.executable}\nimport sys\n"
        f"assert sys.argv[1:4] == ['pr', 'view', '7']\nprint({body!r})\nsys.exit({status})\n"
    )
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")


def _survivors(repo: Path, capsys) -> list[str]:
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": LETS_LIVE})
    ids = _ids(_run(repo, capsys)[1])
    assert len(ids) == 3
    return ids


def test_a_survivor_the_body_gives_a_reason_for_passes(
    repo: Path, capsys, tmp_path: Path, monkeypatch
) -> None:
    ids = _survivors(repo, capsys)
    body = "".join(f"Mutant-Survivor: `{i}` - the log line only\r\n" for i in ids)
    _fake_gh(tmp_path, monkeypatch, body)
    status, out = _run(repo, capsys, "--pr", "7")
    assert status == 0, out
    assert out.count("WAIVED") == 3


@pytest.mark.parametrize("reason", ["", " - ", " - <reason>"])
def test_a_waiver_without_a_reason_is_none(
    repo: Path, capsys, tmp_path: Path, monkeypatch, reason: str
) -> None:
    ids = _survivors(repo, capsys)
    _fake_gh(tmp_path, monkeypatch, "".join(f"Mutant-Survivor: {i}{reason}\n" for i in ids))
    assert _run(repo, capsys, "--pr", "7")[0] == 1


def test_a_body_gh_cannot_read_waives_nothing(
    repo: Path, capsys, tmp_path: Path, monkeypatch
) -> None:
    ids = _survivors(repo, capsys)
    body = "".join(f"Mutant-Survivor: {i} - said\n" for i in ids)
    _fake_gh(tmp_path, monkeypatch, body, status=1)
    status, out = _run(repo, capsys, "--pr", "7")
    assert status == 1
    assert "could not read the body" in out


def test_a_survivor_keeps_its_id_when_its_line_moves(repo: Path, capsys) -> None:
    ids = _survivors(repo, capsys)
    _commit(repo, {"scripts/widget.py": "import os\n\n\n" + WIDGET})
    assert _ids(_run(repo, capsys)[1]) == ids


def test_main_s_own_lines_in_a_merge_ref_are_not_the_pull_request_s(repo: Path, capsys) -> None:
    """GitHub tests the merge of the PR into main's tip, which can be ahead of the event's base."""
    _git(repo, "checkout", "-q", "-b", "pr")
    head = _commit(repo, {"README.md": "y\n"})
    _git(repo, "checkout", "-q", "main")
    _commit(repo, {"scripts/widget.py": WIDGET, "tests/test_widget.py": LETS_LIVE})
    _git(repo, "merge", "-q", "--no-ff", "-m", "merge", "pr")
    status, out = _run(repo, capsys, "--head", head)
    assert status == 0, out
    assert "PASS: 0 run" in out
    assert _run(repo, capsys)[0] == 1, "without --head the range starts at the base"


def test_a_run_without_a_base_is_a_usage_error(capsys) -> None:
    with pytest.raises(SystemExit) as stopped:
        _gate().main([])
    assert stopped.value.code == 2
    assert "--base" in capsys.readouterr().err
