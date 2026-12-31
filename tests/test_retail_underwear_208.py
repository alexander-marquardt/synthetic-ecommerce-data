"""Underwear and nightwear types (gen#208): knickers, tights, vests, slips, shapewear,
dressing gowns and boxers.

:mod:`underwear_rows` holds the styles, :mod:`kit_textured_underwear` and :mod:`kit_textured_bras`
draw them and :mod:`underwear_looks` reads what a record says of itself. These checks hold what
the issue asked for: every type has its range (three styles, three brands), each style draws as
its own shape, each key attribute the issue lists is a structured entry in the export, a count the
record states is the count the drawing shows, and the styles reach the scaled build.
"""

from __future__ import annotations

import collections
import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf

from sized import with_size
from synthetic_ecommerce_data.core.standard import check_catalog
from synthetic_ecommerce_data.domains.retail import (
    attribute_cleanup,
    export,
    image_release,
    kit,
    kit_textured_bras,
    kit_textured_underwear,
    kit_underwear,
    scale,
    underwear_looks,
    underwear_rows,
)

ROWS = underwear_rows.ROWS

#: Each type and every key attribute the issue lists for it (its table), by the export key.
#: Size, color and pack count are pinned as well as the drawn attributes: a table that left
#: the size keys out let a missing size through on the household review. Size is ``size``
#: everywhere but boxers, which sell by ``waist``. Pattern is a colorway (the color value
#: names it), so the color key carries it. Audience is on every record.
KEYS = {
    "Knickers": {"cut", "fabric", "pack_size", "size", "color", "audience"},
    "Tights": {"denier", "finish", "size", "pack_size", "color", "control_top", "audience"},
    "Vest": {"audience", "style", "fabric", "pack_size", "size", "color"},
    "Slip": {"length", "fabric", "strap", "size", "color", "audience"},
    "Shapewear": {"control_level", "shapewear_type", "seamless", "size", "color", "audience"},
    "Dressing Gown": {"fabric", "length", "hood", "belt", "audience", "size", "color"},
    "Boxers": {"fit", "fabric", "pack_size", "waist", "color", "audience"},
}  # fmt: skip

#: The keys a SKU states (the variant axes), so a size or a pack count is per SKU.
VARIANT_KEYS = {
    "Knickers": {"color", "size", "pack_size"},
    "Tights": {"color", "size", "pack_size"},
    "Vest": {"color", "size", "pack_size"},
    "Slip": {"color", "size"},
    "Shapewear": {"color", "size"},
    "Dressing Gown": {"color", "size"},
    "Boxers": {"color", "waist", "pack_size"},
}  # fmt: skip


def _attr(row: underwear_rows.Row, key: str) -> list[str]:
    return [a[2] for a in row.attrs if a[0] == key]


def _svg(row: underwear_rows.Row) -> str:
    return kit.render(row.shape, kit.Fill("solid", "#123456", "#654321"), params=dict(row.params))


def _marks(row: underwear_rows.Row) -> dict[str, int]:
    """The marked groups the drawing holds, by class."""
    return dict(collections.Counter(re.findall(r'<g class="([a-z-]+)"', _svg(row))))


def _expected(row: underwear_rows.Row) -> dict[str, int]:
    """The marks the record's attributes say the drawing must hold."""
    p = dict(row.params)
    one = lambda key, yes: _attr(row, key) == [yes]  # noqa: E731
    out: dict[str, int] = {}
    if row.shape == "knickers":
        out = {"waistband": 1, "leg-opening": 2}
    elif row.shape == "tights":
        out = {"leg": 2, "waistband": 1}
        if one("control_top", "Yes"):
            out["control-panel"] = 1
    elif row.shape == "vest":
        out = {"sleeve": 2} if one("style", "Thermal") else {"strap": 2}
    elif row.shape == "slip":
        out = {"strap": 2}
    elif row.shape == "shapewear":
        kind = _attr(row, "shapewear_type")[0]
        if kind in ("Bodysuit", "Bra-Friendly Bodysuit"):
            out["strap"] = 2
        if kind == "Shorts":
            out["waistband"] = 1
        elif kind == "High-Waisted Brief":
            out.update({"waistband": 1, "leg-opening": 2})
        if one("seamless", "No"):
            out["seam-panel"] = 2
        bands = {"Light": 0, "Medium": 1, "Firm": 2}[_attr(row, "control_level")[0]]
        if bands:
            out["control-band"] = bands
    elif row.shape == "dressing_gown":
        out = {"sleeve": 2, "belt": 1} if one("belt", "Yes") else {"sleeve": 2}
        if one("hood", "Yes"):
            out["hood"] = 1
    elif row.shape == "boxers":
        out = {"leg": 2, "fly": 1, "waistband": 1}
    if p.get("trim") == "lace":
        out["lace-trim"] = 1
    return out


def test_every_type_has_three_styles_from_three_brands() -> None:
    styles: dict[str, list[underwear_rows.Row]] = collections.defaultdict(list)
    for row in ROWS:
        styles[row.product_type].append(row)
    assert set(styles) == set(KEYS) == set(underwear_rows.TYPES)
    thin = {t: (len(rs), len({r.brand for r in rs})) for t, rs in styles.items()}
    assert {t: n for t, n in thin.items() if min(n) < 3} == {}


def test_every_style_draws_as_its_own_underwear_shape() -> None:
    assert {r.code: r.shape for r in ROWS if r.shape not in kit_underwear.SHAPES} == {}
    assert {r.product_type: r.shape for r in ROWS if r.product_type == "Vest"} == {"Vest": "vest"}


@pytest.mark.parametrize("ptype", sorted(KEYS))
def test_every_key_attribute_is_a_structured_entry_in_the_export(ptype: str) -> None:
    missing = {}
    for row in (r for r in ROWS if r.product_type == ptype):
        doc = export.standard_document(row.doc())
        keys = {e["key"] for e in doc["attributes"]}
        keys |= {e["key"] for v in doc["variants"] for e in v["attributes"]}
        keys = with_size(keys | attribute_cleanup.withheld(row.doc()["attributes"]))
        want = {attribute_cleanup.published(k, ptype) for k in KEYS[ptype]}
        if want - keys:
            missing[row.code] = sorted(want - keys)
    assert missing == {}


@pytest.mark.parametrize("ptype", sorted(VARIANT_KEYS))
def test_every_sku_states_its_size_color_and_pack(ptype: str) -> None:
    short = {}
    for row in (r for r in ROWS if r.product_type == ptype):
        doc = export.standard_document(row.doc())
        for v in doc["variants"]:
            got = with_size({e["key"] for e in v["attributes"]})
            if VARIANT_KEYS[ptype] - got:
                short[row.code] = sorted(VARIANT_KEYS[ptype] - got)
    assert short == {}


def test_a_pack_states_its_unit_count_and_a_bigger_pack_costs_less_per_unit() -> None:
    bad = {}
    for row in (r for r in ROWS if getattr(r, "packs", ())):
        by_unit: dict[tuple, dict[int, float]] = collections.defaultdict(dict)
        for s in row.skus():
            label = "Single" if s["units_per_pack"] == 1 else f"{s['units_per_pack']} pack"
            if s["pack_size"] != label:
                bad[row.code] = (s["pack_size"], s["units_per_pack"])
            by_unit[(s["color"], s.get("size", s.get("waist")))][s["units_per_pack"]] = (
                s["price"] / s["units_per_pack"]
            )
        for per in by_unit.values():
            units = [per[n] for n in sorted(per)]
            if any(b > a for a, b in zip(units, units[1:], strict=False)):
                bad[row.code] = per
    assert bad == {}


def test_tights_are_stocked_in_every_denier_the_issue_lists() -> None:
    assert {int(a) for r in ROWS if r.product_type == "Tights" for a in _attr(r, "denier")} >= {
        10, 15, 20, 40, 60, 100
    }  # fmt: skip


def test_patterned_colorways_exist() -> None:
    names = {c[0] for r in ROWS for c in r.colors}
    assert any(re.search(r"Polka Dot|Stripe|Leopard", n) for n in names)


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r.code)
def test_the_drawing_shows_the_marks_its_record_states(row: underwear_rows.Row) -> None:
    """Straps, sleeves, legs, a hood, a belt, control bands and panels, a lace trim: the
    drawing holds one marked group per piece the record's attributes state, and no other."""
    assert _marks(row) == _expected(row)


def test_every_counted_mark_is_drawn_both_present_and_absent_across_the_range() -> None:
    """Each optional mark is present on some record and absent from another, so the
    drawn-count test reads a real difference and not a constant."""
    optional = {"control-panel", "lace-trim", "seam-panel", "control-band", "hood", "sleeve"}
    seen_with = {m for r in ROWS for m in _marks(r)}
    absent_somewhere = {m for m in optional if any(m not in _marks(r) for r in ROWS)}
    assert optional <= seen_with
    assert optional == absent_somewhere


def test_no_underwear_drawing_prints_a_size_or_a_pack_count() -> None:
    """A style's sizes and packs share one image, so a printed one would be wrong for most."""
    printed = {}
    for row in ROWS:
        words = re.findall(r"<text[^>]*>([^<]*)</text>", _svg(row))
        if words:
            printed[row.code] = words
    assert printed == {}


@pytest.mark.timeout(300)
def test_every_underwear_style_reaches_the_100k_build_and_meets_the_standard() -> None:
    docs = scale.documents(scale.build(100_000))
    got = {d["product_id"] for d in docs}
    assert sorted(f"BRD-{r.code}" for r in ROWS if f"BRD-{r.code}" not in got) == []
    mine = [d for d in docs if d["product_id"] in scale.source_ids("underwear_rows")]
    assert len(mine) == len(ROWS)
    assert check_catalog(mine, one_class_per_key=True) == []


def test_kids_sizes_use_the_spelling_the_other_kids_rows_use() -> None:
    """A second spelling of a kids size would split the ``size`` facet."""
    from synthetic_ecommerce_data.domains.retail import prints

    assert underwear_rows.KIDS == prints.KIDS_SIZES


# --- the textured drawings (gen#1200) ---------------------------------------------------------

#: (product type, items in the pack) -> the pictures its built templates hold at least, so an
#: emptied category cannot pass unseen. Bras are in the kit (``bra``), the others in underwear_rows.
FEWEST = {
    ("Bra", 1): 2500,
    ("Boxers", 1): 300, ("Boxers", 2): 60, ("Boxers", 3): 80, ("Boxers", 5): 50,
    ("Dressing Gown", 1): 150,
    ("Knickers", 1): 200, ("Knickers", 3): 200, ("Knickers", 5): 150, ("Knickers", 7): 60,
    ("Pants", 1): 250,
    ("Shapewear", 1): 120,
    ("Slip", 1): 100,
    ("Tights", 1): 90, ("Tights", 2): 90, ("Tights", 3): 35,
    ("Vest", 1): 200, ("Vest", 2): 120, ("Vest", 3): 110,
}  # fmt: skip
WHITE_ON_RED = kit.Fill("solid", "#cc2222", "#ffffff", "#ffffff")


@functools.cache
def _pictures(ptype: str) -> dict[int, list[tuple[dict, dict]]]:
    """Pack count -> one (record, SKU) for each picture of the type."""
    found: dict[int, dict[str, tuple[dict, dict]]] = collections.defaultdict(dict)
    for rec in scale.templates():
        if rec["product_type"] == ptype:
            for sku in rec["skus"]:
                pack = export.drawing_spec(rec, sku).get("pack_count", 1)
                found[pack].setdefault(export.drawing_id(rec, sku), (rec, sku))
    return {pack: list(pairs.values()) for pack, pairs in found.items()}


def _plain(rec: dict, sku: dict) -> bytes:
    return image_release.render(rec, sku, styled=False)


def test_every_type_and_pack_the_catalog_sells_is_measured() -> None:
    types = {ptype for ptype, _ in FEWEST}
    assert {(t, pack) for t in types for pack in _pictures(t)} == set(FEWEST)


@pytest.mark.parametrize("sold", FEWEST, ids=lambda s: f"{s[0]}-{s[1]}")
def test_every_picture_is_textured_and_fills_half_the_product_area(sold: tuple[str, int]) -> None:
    pairs = _pictures(sold[0])[sold[1]]
    assert len(pairs) >= FEWEST[sold]
    short: list[tuple[str, object]] = []
    for rec, sku in pairs:
        svg = _plain(rec, sku)
        got = pf.measure(svg, pf.TURN_AREA)
        if got.cover < 0.5 or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], got))
        if sold[1] > 1 and svg.count(b'class="pack-copy"') != sold[1]:
            short.append((sku["sku"], "does not draw its count"))
    assert short == [], f"{len(short)} of {len(pairs)} {sold}: {short[:3]}"


def test_pants_and_knickers_of_one_cut_are_two_drawings() -> None:
    def drawn(ptype: str) -> dict[str, str]:
        out: dict[str, str] = {}
        for rec, sku in _pictures(ptype)[1]:
            params = dict(export.colorway_drawing(rec, sku).get("params", {}))
            params.pop("fabric", None)  # the two in one cloth
            cut = params.get("cut", "brief")
            out.setdefault(cut, kit.render("knickers", WHITE_ON_RED, params=params))
        return out

    knickers, pants = drawn("Knickers"), drawn("Pants")
    shared = set(knickers) & set(pants)
    assert len(shared) >= 3, (sorted(knickers), sorted(pants))
    assert [cut for cut in sorted(shared) if knickers[cut] == pants[cut]] == []


def _bra_params() -> dict[str, dict]:
    """A bra's title -> the params of its drawing."""
    return {
        rec["title"]: export.colorway_drawing(rec, sku).get("params", {})
        for rec, sku in _pictures("Bra")[1]
    }


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("Non-Wired Sports Bra", "Non-Wired T-Shirt Bra"),
        ("Non-Wired Strapless Bra", "Non-Wired T-Shirt Bra"),
        ("Non-Wired Longline Bra", "Non-Wired Full Cup Bra"),
        ("Non-Wired Plunge Bra", "Non-Wired Balcony Bra"),
        ("Non-Wired Lace Plunge Bra", "Non-Wired Plunge Bra"),
        ("Non-Wired Halterneck Bra", "Non-Wired Racerback Bra"),
        ("Non-Wired Nursing Bra", "Non-Wired Front Fastening Bra"),
        ("Underwired Plunge Bra", "Non-Wired Plunge Bra"),
    ],
)
def test_bras_of_two_kinds_are_two_drawings(one: str, other: str) -> None:
    drawn = []
    for words in (one, other):
        params = [p for title, p in _bra_params().items() if title.endswith(f" {words}")]
        assert params, f"no bra is titled {words}"
        drawn.append(kit.render("bra", WHITE_ON_RED, params=params[0]))
    assert drawn[0] != drawn[1]


@pytest.mark.parametrize("part", ["straps", "band", "cups", "bow"])
def test_a_bras_named_part_is_colored_on_the_drawings_own_outline(part: str) -> None:
    found = [
        (rec, sku)
        for rec, sku in _pictures("Bra")[1]
        if (rec["drawing"].get("detail") or {}).get("part") == part
    ]
    assert found
    for rec, sku in found:
        svg = _plain(rec, sku).decode()
        marked = re.findall(rf'<path d="([^"]+)"[^>]* class="part-{part}"', svg)
        colored = re.findall(rf'<path d="([^"]+)"[^>]*data-part="{part}"', svg)
        assert marked, rec["title"]
        assert set(marked) == set(colored), rec["title"]
        assert f'fill="{rec["drawing"]["detail"]["color"]}"' in svg, rec["title"]


def test_a_bra_is_drawn_as_the_kind_the_fabric_and_the_wiring_its_record_states() -> None:
    def record(title: str, description: str = "", **attributes: str) -> dict:
        return {
            "title": title,
            "description": description,
            "product_type": "Bra",
            "drawing": {"shape": "bra"},
            "attributes": [{"key": k, "value": v} for k, v in attributes.items()],
        }

    read = underwear_looks.params
    row = record("A Balcony Row Bra", bra_style="Plunge", wiring="Underwired", fabric="Lace")
    assert read(row) == {"kind": "plunge", "fabric": "lace", "wired": "yes"}
    assert read(record("Zip Front Sports Bra")) == {
        "kind": "sports", "fabric": "smooth", "wired": "no", "zip": "yes"
    }  # fmt: skip
    assert read(record("Lace-Look Bra", wiring="Non-Wired"))["fabric"] == "smooth"
    assert read(record("Everyday Bra", "An underwired bra."))["wired"] == "yes"


def test_only_the_underwear_reads_its_fabric_for_its_drawing() -> None:
    def fabric(ptype: str, shape: str, value: str = "Cotton Rich") -> dict:
        attributes = [{"key": "fabric", "value": value}] if value else []
        drawing = {"shape": shape}
        return underwear_looks.params(
            {"product_type": ptype, "drawing": drawing, "attributes": attributes}
        )

    assert fabric("Pants", "knickers") == fabric("Slip", "slip") == {"fabric": "cotton_rich"}
    assert fabric("Pants", "trousers") == fabric("Tee", "vest") == fabric("Vest", "vest", "") == {}


def test_every_kind_of_bra_a_record_can_name_has_its_own_drawing() -> None:
    named = {kind for _, kind in underwear_looks.BRA_KINDS} | {"t_shirt"}
    assert named == set(kit_textured_bras.KINDS) | {"sports"}
    drawn = {k: kit.render("bra", WHITE_ON_RED, params={"kind": k}) for k in sorted(named)}
    assert len(set(drawn.values())) == len(named)


@pytest.mark.parametrize("shape", ["bra", *kit_underwear.SHAPES])
def test_a_garment_is_outlined_in_the_kits_ink_and_never_in_its_cloths_color(shape: str) -> None:
    """A house style recolors the ink's outlines only (gen#1194)."""
    svg = kit.render(shape, WHITE_ON_RED)
    outlined = re.findall(r'<path [^>]*fill="#cc2222"[^>]*>', svg)
    assert outlined
    assert [p for p in outlined if f'stroke="{kit.INK}"' not in p] == []
    assert 'stroke="#cc2222"' not in svg


def test_the_underwear_module_registers_the_shapes_it_draws() -> None:
    drawn = {kit.shapes()[shape].__module__ for shape in kit_underwear.SHAPES}
    assert drawn == {kit_textured_underwear.__name__}
    assert kit.shapes()["bra"].__module__ == kit_textured_bras.__name__


def test_a_bra_sold_with_named_straps_shows_them_whatever_its_kind() -> None:
    red = kit.Fill("solid", "#ffffff", "#000000", "#ffffff", detail=("straps", "#cc2222"))
    bare = kit.render(
        "bra", kit.Fill("solid", "#ffffff", "#000000", "#ffffff"), params={"kind": "strapless"}
    )
    assert 'class="part-straps"' not in bare
    assert 'data-part="straps"' in kit.render("bra", red, params={"kind": "strapless"})
