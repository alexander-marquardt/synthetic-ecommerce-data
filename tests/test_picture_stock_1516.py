"""The picture stock table: one row per category, flat and realistic ones first (gen#1516).

``scripts/picture_stock_1516.py`` joins the fill sweep, the stored picture styles, the redraw
groups and the demo's recorded top 12. These tests hold the join to fixed rows.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

from synthetic_ecommerce_data.picture_styles import Style

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "picture_stock_1516", REPO / "scripts" / "picture_stock_1516.py"
)
assert _spec is not None and _spec.loader is not None
ps = importlib.util.module_from_spec(_spec)
sys.modules["picture_stock_1516"] = ps
_spec.loader.exec_module(ps)

STYLES = {
    "Kitten Heels": Style("realistic", "rule", "retail"),
    "Clogs": Style("realistic", "rule", "retail"),
    "Hardback": Style("realistic", "rule", "retail"),
    "Fruit": Style("realistic", "rule", "retail"),
    "bolt_hex": Style("technical", "rule", "industrial"),
}


def _row(ptype: str, kit: str, products: int, flat: bool = True, shape: str = "s") -> dict:
    return {"type": ptype, "kit": kit, "shape": shape, "products": products, "skus": products * 9,
            "area": 0.25, "flat": flat}  # fmt: skip


TYPES = [
    _row("Kitten Heels", "kit_footwear", 5),
    _row("Clogs", "kit_footwear", 70),
    _row("Hardback", "kit_books", 8),
    _row("Fruit", "kit_produce", 90, flat=False),
    _row("bolt_hex", "industrial/figures", 400),
]
HITS = {"queries": {"clogs": [["retail", "Clogs", "s", 9]], "m8": [["i", "bolt_hex", "s", 12]]}}


def _stock(open_issues: set[int], hits: dict = HITS) -> dict[str, dict]:
    return {r["type"]: r for r in ps.stock(TYPES, STYLES, hits, open_issues)}


def test_rows_come_most_products_first() -> None:
    assert list(_stock({1190})) == ["bolt_hex", "Fruit", "Clogs", "Hardback", "Kitten Heels"]


def test_products_rank_before_skus_and_skus_break_a_tie() -> None:
    types = [
        _row("Clogs", "kit_footwear", 5) | {"skus": 100},
        _row("Fruit", "kit_produce", 7) | {"skus": 10},
        _row("Hardback", "kit_books", 5) | {"skus": 200},
    ]
    assert [r["type"] for r in ps.stock(types, STYLES, HITS, set())] == [
        "Fruit", "Hardback", "Clogs"
    ]  # fmt: skip


@pytest.mark.parametrize(
    ("ptype", "issue"),
    [("Clogs", "#1190"), ("Hardback", "to file"), ("Fruit", "-"), ("bolt_hex", "-")],
    ids=["open-group", "no-group", "textured", "technical"],
)
def test_only_a_flat_realistic_row_has_a_redraw_issue(ptype: str, issue: str) -> None:
    assert _stock({1190, 1111, 1215}).get(ptype, {}).get("issue") == issue


def test_a_closed_redraw_issue_does_not_cover_a_row() -> None:
    assert _stock(set()).get("Clogs", {}).get("issue") == "to file"


def test_slots_of_a_shape_since_redrawn_go_to_the_types_main_shape() -> None:
    types = [_row("Cider", "kit_beer", 9, shape="can"), _row("Cider", "kit_beer", 2, shape="keg")]
    hits = {"queries": {"cider": [["r", "Cider", "old", 3], ["r", "Cider", "keg", 1]]}}
    assert ps.demo_slots(types, hits) == {("Cider", "can"): 3, ("Cider", "keg"): 1}


def test_a_type_with_no_stored_style_is_refused() -> None:
    raised = False
    try:
        ps.stock([_row("New Type", "kit", 1)], STYLES, HITS, set())
    except KeyError:
        raised = True
    assert raised


def test_the_page_counts_and_marks_the_flat_realistic_rows() -> None:
    rows = list(_stock({1190}).values())
    assert ps.counts(rows) == {
        "categories": 5, "types": 5, "flat": 4, "textured": 1, "technical": 1, "realistic": 4,
        "due": 3, "due_in_demo": 1, "due_to_file": 1,
    }  # fmt: skip
    text = ps.page(rows, "abc123")
    assert "main at `abc123`" in text
    assert text.index("| Clogs |") < text.index("| Fruit |") < text.index("| bolt_hex |")
    assert (
        "| Clogs | `kit_footwear`: s | 70 | 630 | realistic (rule) | flat | 25% | **9** | #1190 |"
    ) in text


def test_the_command_writes_the_page_from_the_sweeps_rows(tmp_path: Path) -> None:
    sweep, issues, out = (tmp_path / n for n in ("rows.json", "open.json", "stock.md"))
    boots = _row("Chelsea Boots", "kit_footwear", 3, shape="shoe")
    sweep.write_text(json.dumps({"types": [boots]}), encoding="utf-8")
    issues.write_text(json.dumps([{"number": 1190}]), encoding="utf-8")
    argv = ["--rows", sweep, "--open-issues", issues, "--commit", "abc123", "--out", out]
    assert ps.main([str(a) for a in argv]) == 0
    text = out.read_text(encoding="utf-8") if out.exists() else ""
    assert "| Chelsea Boots | `kit_footwear`: shoe | 3 |" in text
    assert "#1190 |" in text


def test_each_row_stands_in_the_section_of_its_style_and_reading() -> None:
    types = [
        _row(f"{style} {flat}", "kit", 1, flat=flat)
        for style in ("realistic", "technical")
        for flat in (True, False)
    ]
    styles = {r["type"]: Style(r["type"].split()[0], "rule", "retail") for r in types}
    hits = {"queries": {"q": [["r", "realistic True", "s", 1]]}}
    rows = ps.stock(types, styles, hits, set())
    assert ps.counts(rows)["due_in_demo"] == 1  # one slot is enough
    sections = ps.page(rows, "abc123").split("\n## ")[2:]  # after the ten to redraw first
    assert [(s.split(":")[0].split("\n")[0], s.count("| `kit`: s |")) for s in sections] == [
        ("Flat and realistic", 1),
        ("Textured and realistic", 1),
        ("Flat and technical", 1),
        ("Textured and technical", 1),
    ]
    for section, name in zip(
        sections,
        ("realistic True", "realistic False", "technical True", "technical False"),
        strict=True,
    ):
        assert f"\n| {name} |" in section


def test_the_page_names_the_ten_to_redraw_first_by_demo_slots_then_products() -> None:
    names = [f"Type {i:02}" for i in range(12)]
    types = [_row(n, "kit_footwear", 100 - i) for i, n in enumerate(names)]
    types += [_row("Fruit", "kit_produce", 900, flat=False), _row("bolt_hex", "industrial/f", 900)]
    styles = STYLES | {n: Style("realistic", "rule", "retail") for n in names}
    hits = {"queries": {"q": [["r", "Type 11", "s", 2], ["r", "Type 05", "s", 7],
                              ["r", "bolt_hex", "s", 3]]}}  # fmt: skip
    text = ps.page(ps.stock(types, styles, hits, {1190}), "abc123")
    _, _, after = text.partition("## The ten to redraw first\n")
    ten = [line.split(" (")[0] for line in after.split("\n## ")[0].splitlines() if ". " in line]
    order = ["Type 05", "Type 11", *names[:5], *names[6:9]]
    assert [t for t in ten if t[0].isdigit()] == [f"{i}. {n}" for i, n in enumerate(order, 1)]
