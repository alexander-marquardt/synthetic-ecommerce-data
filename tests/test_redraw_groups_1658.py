"""Each family of kits registers in a file of its own (gen#1658).

``scripts/redraw_order_1129.py`` builds ``NAMED``, ``GROUPS`` and ``NO_REDRAW`` from every file of
``scripts/redraw_groups_1129/``, so two pull requests on different kits edit no common line. A
duplicate, a misspelled key and a group nobody titled stop the script with the file's name.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "redraw_order_1129.py"
_spec = importlib.util.spec_from_file_location("redraw_order_1129_files", SCRIPT)
assert _spec is not None and _spec.loader is not None
ro = importlib.util.module_from_spec(_spec)
sys.modules["redraw_order_1129_files"] = ro
_spec.loader.exec_module(ro)

COATS = {"issue": 9, "title": "Coats", "place": 2, "kits": ["kit_coats"]}


def _folder(path: Path, **families: object) -> Path:
    for name, family in families.items():
        text = family if isinstance(family, str) else json.dumps(family)
        (path / f"{name}.json").write_text(text, encoding="utf-8")
    return path


def test_the_tables_are_built_from_the_files_by_tier_and_place(tmp_path: Path) -> None:
    folder = _folder(
        tmp_path,
        a=COATS,
        b={"issue": 7, "title": "Tools", "tier": 3, "place": 1, "kits": ["saw"], "types": ["Saw"]},
        c={"issue": 8, "title": "Bread", "tier": 1, "place": 2, "kits": ["kit_bread"]},
        d={"issue": 6, "title": "Milk", "tier": 1, "place": 1, "kits": ["kit_dairy"]},
        e={"issue": 5, "title": "Pets", "place": 2, "kits": ["kit_pets"]},
        f={"no_redraw": {"kit_books": "fills 55% or more"}},
        g={"no_redraw": {"kit:sandal": "no template draws it"}},
    )
    assert ro.load(folder) == (
        (
            ro.Group("Milk", ("kit_dairy",), 6, ro.NAMED_TIER),
            ro.Group("Bread", ("kit_bread",), 8, ro.NAMED_TIER),
        ),
        (
            ro.Group("Tools", ("saw",), 7, ro.INDUSTRIAL_TIER, ("Saw",)),
            ro.Group("Pets", ("kit_pets",), 5, ro.RETAIL_TIER),
            ro.Group("Coats", ("kit_coats",), 9, ro.RETAIL_TIER),
        ),
        {"kit_books": "fills 55% or more", "kit:sandal": "no template draws it"},
    )


def test_two_files_add_kits_to_one_group_and_neither_edits_its_file(tmp_path: Path) -> None:
    """Four open pull requests each gave gen#1204 a kit, on the same line."""
    folder = _folder(
        tmp_path,
        a_puffers={"issue": 9, "kits": ["kit_puffers"]},
        coats=COATS,
        suits={"issue": 9, "kits": ["kit_suits", "kit:tie"]},
    )
    (group,) = ro.load(folder)[1]
    assert (group.title, group.issue) == ("Coats", 9)
    assert sorted(group.kits) == ["kit:tie", "kit_coats", "kit_puffers", "kit_suits"]


@pytest.mark.parametrize(
    ("second", "says"),
    [
        ({"issue": 9, "kits": ["kit_coats"]}, r"b\.json: kit_coats is in a\.json already"),
        ({"no_redraw": {"kit_coats": "why"}}, r"b\.json: kit_coats is in a\.json already"),
        ({"issue": 9, "kits": ["kit_x", "kit_x"]}, r"b\.json: kit_x is in b\.json already"),
        ({"issue": 9, "title": "Hats", "place": 3}, r"b\.json: another file titles issue 9"),
        ({"issue": 9, "kit": ["kit_hats"]}, r"b\.json: unknown keys \['kit'\]"),
        ({"issue": 9, "types": ["Hat"]}, r"b\.json: unknown keys \['types'\]"),
        ({"issue": 10, "kits": ["kit_hats"]}, r"titles the issues \[10\]"),
        ('{"no_redraw": {"kit_x": "a", "kit_x": "b"}}', r"twice: \['kit_x', 'kit_x'\]"),
    ],
)
def test_a_wrong_file_stops_the_script(tmp_path: Path, second: object, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        ro.load(_folder(tmp_path, a=COATS, b=second))


def test_a_kit_with_no_entry_is_named_and_its_row_stops_the_order() -> None:
    assert ro.ungrouped({"widget": "kit_unknown"}) == ["kit_unknown:widget"]
    with pytest.raises(KeyError, match="no redraw group holds kit_unknown Widget"):
        ro.group_of({"kit": "kit_unknown", "type": "Widget", "shape": "widget"})


def test_every_file_of_the_folder_is_read() -> None:
    files = [json.loads(p.read_text(encoding="utf-8")) for p in ro.FAMILIES.iterdir()]
    assert files
    kits = [k for f in files for k in f.get("kits", ())]
    assert sorted(kits) == sorted(k for g in (*ro.NAMED, *ro.GROUPS) for k in g.kits)
    assert {k for f in files for k in f.get("no_redraw", ())} == ro.NO_REDRAW.keys()
