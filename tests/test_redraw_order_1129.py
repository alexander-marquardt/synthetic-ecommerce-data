"""The redraw order puts the named redraws first, then retail by the demo's top 12 (gen#1129).

``scripts/redraw_order_1129.py`` orders the sweep's type rows into one redraw issue per kit group.
These tests hold the order to fixed rows, and the recorded top 12 and the group list to their
shape: no drawn-to-scale type and no type at or over the floor is ever in the order, no row falls
outside the groups, and every group names its own filed issue.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import kit

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "redraw_order_1129", REPO / "scripts" / "redraw_order_1129.py"
)
ro = importlib.util.module_from_spec(_spec)
sys.modules["redraw_order_1129"] = ro
_spec.loader.exec_module(ro)

NAMED = (
    ro.Group("First", ("kit_first",), 11, ro.NAMED_TIER),
    ro.Group("Second", ("kit_second",), 12, ro.NAMED_TIER, ("Cider",)),
)
GROUPS = (
    ro.Group("Boots", ("kit_boots",), 1),
    ro.Group("Dresses", ("kit:dress",), 2),
    ro.Group("Tins", ("kit:tin",), 3),
    ro.Group("Hammers", ("industrial/figures",), 4, ro.INDUSTRIAL_TIER),
)
NO_HITS = {"queries": {}}


def _row(kit: str, ptype: str, shape: str = "s", area: float = 0.1, **over: object) -> dict:
    return {"kit": kit, "type": ptype, "shape": shape, "skus": 10, "area": area} | {
        "in_scope": True,
        **over,
    }


def _order(types: list[dict], hits: dict = NO_HITS) -> list[dict]:
    return ro.order(types, hits, NAMED, GROUPS)


def _titles(rows: list[dict]) -> list[str]:
    return [r["group"].title for r in rows]


def _hits(*rows: list) -> dict:
    return {"queries": {"q": list(rows)}}


def test_the_named_redraws_come_first_in_their_own_order_even_with_no_type_left() -> None:
    hits = _hits(["retail", "Boot", "s", 12])
    rows = _order([_row("kit_boots", "Boot"), _row("kit_second", "Milk")], hits)
    assert _titles(rows) == ["First", "Second", "Boots"]
    assert rows[0]["types"] == []
    assert rows[0]["area"] is None


def test_retail_groups_order_by_top_12_slots_before_area() -> None:
    types = [
        _row("kit_boots", "Boot", area=0.01),
        _row("kit", "Dress", "dress", area=0.4),
        _row("kit", "Beans", "tin", area=0.2),
    ]
    hits = _hits(["retail", "Dress", "dress", 5], ["retail", "Dress", "other", 9])
    assert _titles(_order(types, hits))[2:] == ["Dresses", "Boots", "Tins"]
    assert _order(types, hits)[2]["slots"] == 5


def test_groups_with_equal_slots_order_by_worst_median_area() -> None:
    types = [
        _row("kit_boots", "Boot", area=0.1),
        _row("kit_boots", "Shoe", area=0.3),
        _row("kit_boots", "Clog", area=0.4),
        _row("kit", "Dress", "dress", area=0.2),
    ]
    assert _titles(_order(types))[2:] == ["Dresses", "Boots"]
    assert _order(types)[3]["area"] == 0.3


def test_the_industrial_groups_come_last_whatever_they_fill() -> None:
    types = [_row("industrial/figures", "hammer_claw"), _row("kit_boots", "Boot", area=0.45)]
    hits = _hits(["industrial", "hammer_claw", "s", 12])
    assert _titles(_order(types, hits))[2:] == ["Boots", "Hammers"]


def test_a_drawn_to_scale_type_is_never_in_the_order() -> None:
    types = [
        _row("industrial/figures", "hex_bolt", in_scope=False),
        _row("industrial/figures", "hammer_claw"),
        _row("industrial/nuts", "nut_hex", in_scope=False),
    ]
    hits = _hits(["industrial", "hex_bolt", "s", 12])
    rows = _order(types, hits)
    assert [t["type"] for r in rows for t in r["types"]] == ["hammer_claw"]
    assert rows[-1]["slots"] == 0


@pytest.mark.parametrize(("area", "listed"), [(0.499, True), (0.5, False), (0.7, False)])
def test_only_a_picture_under_half_the_product_area_is_redrawn(area: float, listed: bool) -> None:
    assert ("Boots" in _titles(_order([_row("kit_boots", "Boot", area=area)]))) is listed


def test_a_row_of_no_group_raises() -> None:
    with pytest.raises(KeyError, match="kit_unknown Widget"):
        _order([_row("kit_unknown", "Widget")])
    with pytest.raises(KeyError, match="kit Cake"):
        _order([_row("kit", "Cake", "cake")])


def test_a_kit_that_holds_several_kinds_is_split_by_shape() -> None:
    types = [_row("kit", "Dress", "dress"), _row("kit", "Beans", "tin")]
    assert {r["group"].title: [t["type"] for t in r["types"]] for r in _order(types)[2:]} == {
        "Dresses": ["Dress"],
        "Tins": ["Beans"],
    }


def test_a_named_type_goes_to_its_named_redraw_wherever_it_is_drawn() -> None:
    rows = _order([_row("kit", "Cider", "tin"), _row("kit", "Beans", "tin")])
    assert [t["type"] for t in rows[1]["types"]] == ["Cider"]
    assert [t["type"] for t in rows[2]["types"]] == ["Beans"]


def test_the_table_names_each_groups_issue_kits_and_numbers() -> None:
    hits = _hits(["retail", "Boot", "s", 7])
    lines = ro.order_table(_order([_row("kit_boots", "Boot", area=0.25)], hits)).splitlines()
    assert lines[2] == "| 1 | First | gen#11 | `kit_first` | 0 | 0 | - | 0 |"
    assert lines[4] == "| 3 | Boots | gen#1 | `kit_boots` | 1 | 10 | 25% | 7 |"


def test_the_table_rounds_a_count_of_a_thousand_or_more_to_a_hundred() -> None:
    """An exact count can equal a figure the build measures (tests/test_measured_figures.py)."""

    def printed(skus: int) -> str:
        rows = _order([_row("kit_boots", "Boot", area=0.25, skus=skus)])
        return ro.order_table(rows).splitlines()[4].split(" | ")[5]

    assert {n: printed(n) for n in (999, 1000, 1009, 28830)} == {
        999: "999",
        1000: "1,000",
        1009: "1,000",
        28830: "28,800",
    }


def test_the_script_prints_the_table_of_a_rows_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rows = tmp_path / "rows.json"
    rows.write_text(json.dumps({"types": [_row("kit_footwear", "Sandals", "shoe", area=0.05)]}))
    assert ro.main(["--rows", str(rows)]) == 0
    assert "| Shoes and boots | gen#" in capsys.readouterr().out


def test_the_recorded_top_12_holds_every_slot_of_the_60_seeds() -> None:
    hits = json.loads(ro.HITS.read_text(encoding="utf-8"))
    assert "seed_queries.json" in hits["_recorded"]
    assert len(hits["queries"]) == 60
    assert {sum(n for *_, n in rows) for rows in hits["queries"].values()} == {hits["top"]} == {12}
    assert sum(ro.slots(hits).values()) == sum(hits["_resolved"].values()) == 720


def test_every_group_names_its_own_filed_issue_and_its_own_kits() -> None:
    issues = [g.issue for g in (*ro.NAMED, *ro.GROUPS)]
    assert all(issues)
    assert len(set(issues)) == len(issues)
    kits = [k for g in (*ro.NAMED, *ro.GROUPS) for k in g.kits]
    assert len(set(kits)) == len(kits)


def test_the_bath_and_shave_kit_goes_to_the_beauty_redraw() -> None:
    """The kit was merged after the sweep was posted, so no group held it and the script stopped."""
    holders = [g.issue for g in (*ro.NAMED, *ro.GROUPS) if "kit_bath_shave" in g.kits]
    assert holders == [1207]
    rows = ro.order([_row("kit_bath_shave", "Shave Gel", "shave_gel_can")], NO_HITS)
    assert [(r["group"].issue, [t["type"] for t in r["types"]]) for r in rows if r["types"]] == [
        (1207, ["Shave Gel"])
    ]


def test_the_baking_types_go_to_their_own_redraws() -> None:
    """A mix is a grocery pack and a tin is cookware, so the kit is split by shape."""
    names = ("kit_baking:brownie_mix", "kit_baking:brownie_tin")
    holders = {k: [g.issue for g in (*ro.NAMED, *ro.GROUPS) if k in g.kits] for k in names}
    assert holders == {names[0]: [1195], names[1]: [1208]}
    types = [
        _row("kit_baking", "Brownie Mix", "brownie_mix"),
        _row("kit_baking", "Brownie Tin", "brownie_tin"),
    ]
    assert {
        r["group"].issue: [t["type"] for t in r["types"]]
        for r in ro.order(types, NO_HITS)
        if r["types"]
    } == {1195: ["Brownie Mix"], 1208: ["Brownie Tin"]}


def test_every_retail_shape_is_in_a_redraw_group_or_says_why_not() -> None:
    """A kit that merges after a sweep used to stop the order script (gen#1129)."""
    shapes = {
        name: getattr(fn, "func", fn).__module__.rsplit(".", 1)[-1]
        for name, fn in kit.shapes().items()
    }
    assert ro.ungrouped(shapes) == [], "add each to a Group, or to NO_REDRAW with its reason"
    real = {k for s, m in shapes.items() for k in (m, f"{m}:{s}")}
    assert ro.NO_REDRAW.keys() <= real, "NO_REDRAW names a kit or shape that is gone"


def test_an_ungrouped_shape_is_named_and_a_held_one_is_not() -> None:
    shapes = {"widget": "kit_unknown", "shoe": "kit_footwear", "tin": "kit", "brownie_mix": "kit"}
    assert ro.ungrouped(shapes) == ["kit:brownie_mix", "kit_unknown:widget"]


def _issue(kit_: str, ptype: str, shape: str) -> int | None:
    """The issue of the row's group, ``None`` when no group holds it."""
    try:
        issue: int = ro.group_of(_row(kit_, ptype, shape)).issue
    except KeyError:
        return None
    return issue


def test_each_type_a_fill_exception_lists_goes_to_the_issue_it_names() -> None:
    """Two lists name a type's redraw issue: they agree, Desk included (gen#1516)."""
    listed = json.loads((REPO / "tests/data/picture_fill_exceptions_1373.json").read_text())
    wrong = {
        (e["kit"], e["type"], e["shape"]): (got, e["issue"])
        for e in listed["redraw"]
        if (got := _issue(e["kit"], e["type"], e["shape"])) != e["issue"]
    }
    assert wrong == {}


#: The flat ``realistic`` categories of 2026-12-30 (b26a1849) that fill half the area, so no fill
#: redraw named them, by the open issue that gives them the textured style.
TEXTURE = {
    1195: ["kit:box Chocolate Box", "kit_dairy:yogurt Yogurt"],
    1546: [
        "kit_furniture:chest_of_drawers Chest of Drawers",
        "kit_storage_furniture:bar_cabinet Drinks Cabinet",
        "kit_decor_pieces:wall_art Wall Art",
        "kit_bath_kitchen:tile Tile",
        "kit_bath_kitchen:cabinet_pull Cabinet Hardware",
    ],
    1547: [
        "kit_paper:toilet_roll Toilet Paper",
        "kit_health_feminine:sanitary_pad_pack Sanitary Pads",
        "kit_health_feminine:liner_pack Panty Liners",
        "kit_health_care:pad_pack Incontinence Pads",
        "kit_beauty_cotton:cotton_pad_pack Cotton Pads",
        "kit_beauty_cotton:cotton_wool_bag Cotton Wool",
        "kit_beauty:false_nails False Nails",
        "kit_beauty:eye_patches Eye Patches",
    ],
    1548: [
        "kit_books:book_cover Book",
        "kit_office:spiral_notebook Spiral Notebook",
        "kit_toys_learning:learning_toy Learning Toy",
        "kit_toys_learning:craft_tub Arts and Crafts Kit",
        "kit_toys_craft:craft_kit Arts and Crafts Kit",
        "kit_toys_games:board_game Board Game",
        "kit_toys_play:card_game Card Game",
        "kit_toys_games:jigsaw Jigsaw Puzzle",
        "kit_toys_role_play:role_play Role Play Toy",
        "kit_toy_word_decoys:gift_card Gift Card",
    ],
    1549: [
        "kit_large_appliances:fridge Fridge & Freezer",
        "kit_large_appliances:dishwasher Dishwasher",
        "kit_cooking:hob Hob",
        "kit_cooking:built_in_oven Built-in Oven",
        "kit_cooking:range_cooker Range Cooker",
        "kit_electronics:tablet Tablet",
    ],
    1550: [
        "kit_sewing_notions:sewing_pins Sewing Pins",
        "kit_sewing_notions:sewing_needles Sewing Needles",
        "kit_sewing_notions:embroidery_kit Embroidery Kit",
        "kit_sewing:fabric Fabric",
        "kit_costumes:costume Costume",
        "kit_costumes:costume_mask Costume Mask",
        "kit_costumes:novelty_headband Costume Accessory",
        "kit_costumes:fake_mustache Costume Accessory",
        "kit_goods:cable_ties Cable Ties",
        "kit_drills:drill_bit_set Drill Bit Set",
        "kit_large_appliances:fridge_magnet Fridge Magnets",
    ],
}


@pytest.mark.parametrize("issue", sorted(TEXTURE))
def test_a_flat_picture_that_fills_its_area_goes_to_its_texture_redraw(issue: int) -> None:
    got = {}
    for line in TEXTURE[issue]:
        unit, ptype = line.split(" ", 1)
        got[line] = _issue(unit.split(":")[0], ptype, unit.split(":")[1])
    assert got == dict.fromkeys(TEXTURE[issue], issue)


def test_a_technical_type_is_never_in_the_order() -> None:
    """Motor Oil is bought on its viscosity grade: its picture is right as it is (gen#1516)."""
    types = [
        _row("kit_automotive", "Motor Oil", "fluid_jug"),
        _row("kit_automotive", "Seat Cover", "seat_cover"),
    ]
    assert [r["type"] for r in ro.redraws(types)] == ["Seat Cover"]
