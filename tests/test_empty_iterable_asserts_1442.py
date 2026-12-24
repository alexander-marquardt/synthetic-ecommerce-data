"""A test that asserts over an iterable which can be empty judges nothing (#1442).

``for row in rows: assert ok(row)`` passes when ``rows`` is empty, and so do
``assert all(ok(r) for r in rows)`` and ``for r in rows: bad.append(r)`` followed by
``assert not bad``. When a product type is renamed, a test that filters rows on the old
name goes on passing while it checks no row.

The detector is core's ``scripts/census_empty_iterable_asserts.py``, vendored under
``vendor/prism/``. This gate holds its census of ``tests/`` to the ratchet file: a site the
file does not list is refused, and so is a line whose site is gone, so the list only
shrinks. A listed site is not a known defect: it is one nobody has read. How to repair a
site, and what the detector cannot see: docs/empty-iterable-asserts.md.
"""

from __future__ import annotations

import dataclasses
import functools
import importlib.util
import sys
import textwrap
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "vendor" / "prism" / "scripts" / "census_empty_iterable_asserts.py"
RATCHET = ROOT / "tests" / "data" / "empty_iterable_asserts_ratchet_1442.txt"

REPAIR = (
    'Put `assert rows, "<why there must be some>"` before the loop, naming the iterable, or make '
    "the helper that builds it refuse an empty result. If you read the site and it cannot be "
    "empty, put `# NON-EMPTY-BY: <reason>` on its line or the line above. Do not add a line to "
    "the ratchet file (docs/empty-iterable-asserts.md)."
)


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("census_empty_iterable_asserts", SCRIPT)
    assert spec is not None and spec.loader is not None, f"{SCRIPT} is missing"
    module = importlib.util.module_from_spec(spec)
    # ``@dataclass`` resolves the class's module through ``sys.modules``.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


census = _load()


def _one_quote(text: str) -> str:
    """*text* with one quote style. A site's key holds ``ast.unparse`` of its iterable, and
    Python 3.12.3 and 3.12.15 quote an f-string that holds a string differently."""
    return text.replace('"', "'")


def _judge(tests_dir: Path, ratchet_text: str) -> tuple[list[str], list[str]]:
    """The judged sites the ratchet lacks, and the ratchet lines no site has."""
    sites = [
        dataclasses.replace(site, iterable=_one_quote(site.iterable))
        for site in census.census(tests_dir)
    ]
    new, stale = census.ratchet(sites, census.read_baseline(_one_quote(ratchet_text)))
    return new, stale


@functools.cache
def _repository() -> tuple[list[str], list[str]]:
    """The verdict on this tree, computed once: the walk takes about 15 s."""
    return _judge(ROOT / "tests", RATCHET.read_text(encoding="utf-8"))


def test_no_new_site() -> None:
    new, _ = _repository()
    assert not new, (
        f"{len(new)} assertion(s) in tests/ pass over an iterable that can be empty (#1442):\n  "
        + "\n  ".join(new)
        + f"\n{REPAIR}"
    )


def test_no_stale_line() -> None:
    _, stale = _repository()
    assert not stale, (
        f"{len(stale)} line(s) of {RATCHET.relative_to(ROOT)} name a site that is gone. "
        "Delete them; the list only shrinks:\n  " + "\n  ".join(stale)
    )


def test_the_ratchet_file_is_sorted() -> None:
    lines = [
        line
        for line in RATCHET.read_text(encoding="utf-8").splitlines()
        if line and not line.startswith("#")
    ]
    assert lines == sorted(lines), "keep the ratchet file sorted, so a diff of it reads"


# ---- the gate, planted on a throwaway tests directory ----

FILTERED_LOOP = """
    def test_a_tent_states_its_berth():
        for row in [r for r in load() if r["product_type"] == "Tent"]:
            assert row["berth"]
"""
ASSERT_ALL = """
    def test_every_row_has_a_title():
        assert all(r["title"] for r in load())
"""
COLLECT = """
    def test_no_row_lacks_a_title():
        bad = []
        for row in load():
            if not row["title"]:
                bad.append(row)
        assert not bad
"""
GUARDED = """
    def test_a_tent_states_its_berth():
        rows = [r for r in load() if r["product_type"] == "Tent"]
        assert rows, "no tent"
        for row in rows:
            assert row["berth"]
"""


def _plant(tmp_path: Path, source: str) -> Path:
    nested = tmp_path / "deep"
    nested.mkdir(exist_ok=True)
    (nested / "test_planted.py").write_text(textwrap.dedent(source), encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize(
    ("source", "prefix"),
    [
        pytest.param(
            FILTERED_LOOP, "test_planted.py::test_a_tent_states_its_berth::A::", id="loop"
        ),
        pytest.param(ASSERT_ALL, "test_planted.py::test_every_row_has_a_title::A::", id="all"),
        pytest.param(COLLECT, "test_planted.py::test_no_row_lacks_a_title::B::", id="collect"),
    ],
)
def test_a_site_the_ratchet_lacks_is_refused_and_a_listed_one_is_not(
    tmp_path: Path, source: str, prefix: str
) -> None:
    tests_dir = _plant(tmp_path, source)
    new, stale = _judge(tests_dir, "# an empty ratchet\n")
    assert [line[: len(prefix)] for line in new] == [prefix]
    assert stale == []
    assert _judge(tests_dir, new[0] + "\n") == ([], [])


def test_the_quote_style_of_a_listed_site_does_not_matter(tmp_path: Path) -> None:
    source = """
        def test_no_digit():
            for hit in DIGIT.finditer(f"{row['title']}"):
                assert not hit
    """
    key = "test_planted.py::test_no_digit::A::DIGIT.finditer(f{q}{{row['title']}}{q})"
    tests_dir = _plant(tmp_path, source)
    for quote in ("'", '"'):
        assert _judge(tests_dir, key.format(q=quote)) == ([], []), quote


def test_a_line_whose_site_was_repaired_is_refused(tmp_path: Path) -> None:
    listed, _ = _judge(_plant(tmp_path, FILTERED_LOOP), "")
    assert len(listed) == 1
    assert _judge(_plant(tmp_path, GUARDED), listed[0]) == ([], listed)


def test_a_new_site_is_not_paid_for_by_a_repaired_one(tmp_path: Path) -> None:
    listed, _ = _judge(_plant(tmp_path, FILTERED_LOOP), "")
    new, stale = _judge(_plant(tmp_path, ASSERT_ALL), listed[0])
    assert len(new) == 1
    assert stale == listed
