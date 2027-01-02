"""Underwear drawn values (gen#245): a different cut, slip length or denier is a different drawing.

``test_retail_underwear_208.py`` counts the marked groups a record states (straps, legs, a hood,
a belt, bands). It cannot see a drawing param that changes the outline or the opacity rather than
a count, so two hand mutants survived it: a thong drawn as a brief
(``underwear_rows.CUTS["Thong"] = "brief"``) and every slip hung at the same length
(``kit_textured_underwear.SLIP_CUTS`` all 322). These checks render each distinct value of a drawn
attribute and assert the renders are as many as the values.

The metric is :func:`_identical_values`: the values of one attribute whose drawings are the same.
:data:`KNOWN_SAME` is the whole list of them, each with the reason it is right; any other pair
is a value the shopper is told about and the picture does not show.
"""

from __future__ import annotations

import collections
import dataclasses
import hashlib
import json
import re
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import (
    kit,
    kit_textured_bras,
    kit_textured_underwear,
    kit_underwear,
    pack_copies,
    textured_looks,
    underwear_looks,
    underwear_rows,
)

ROWS = underwear_rows.ROWS

#: (product type, the attribute a shopper reads, the drawing param it is drawn through).
DRAWN = [
    ("Knickers", "cut", "cut"),
    ("Tights", "denier", "denier"),
    ("Tights", "finish", "finish"),
    ("Tights", "control_top", "control"),
    ("Vest", "style", "style"),
    ("Slip", "length", "length"),
    ("Shapewear", "shapewear_type", "type"),
    ("Shapewear", "seamless", "seamless"),
    ("Shapewear", "control_level", "control"),
    ("Dressing Gown", "length", "length"),
    ("Dressing Gown", "hood", "hood"),
    ("Boxers", "fit", "fit"),
]  # fmt: skip

#: The values that share a drawing, by (type, attribute), and why.
KNOWN_SAME = {
    # A full brief is the brief cut with full back coverage: one outline, two names.
    ("Knickers", "cut"): [{"Briefs", "Full Briefs"}],
    # Sheer and opaque are the denier (the opacity) and patterned is the colorway's print, so
    # only a fleece lining adds a mark of its own.
    ("Tights", "finish"): [{"Opaque", "Patterned", "Sheer"}],
}  # fmt: skip


def _attr(row: underwear_rows.Row, key: str) -> str:
    return next(a[2] for a in row.attrs if a[0] == key)


def _baseline(rows: list[underwear_rows.Row]) -> dict[str, str]:
    """The most common value of every param in a type, so a value is compared on its own."""
    seen: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for row in rows:
        for key, value in row.params:
            seen[key][value] += 1
    return {key: counts.most_common(1)[0][0] for key, counts in seen.items()}


def _renders(ptype: str, attr: str, param: str) -> dict[str, str]:
    """Each distinct value of ``attr`` drawn through its param, the other params held fixed."""
    rows = [r for r in ROWS if r.product_type == ptype]
    base = _baseline(rows)
    fill = kit.Fill("solid", "#123456", "#654321")
    out: dict[str, set[str]] = collections.defaultdict(set)
    for row in rows:
        params = {**base, param: dict(row.params)[param]}
        out[_attr(row, attr)].add(kit.render(row.shape, fill, params=params))
    assert {v: len(s) for v, s in out.items() if len(s) != 1} == {}, "one value, two drawings"
    return {value: next(iter(svgs)) for value, svgs in out.items()}


def _identical_values(ptype: str, attr: str, param: str) -> list[set[str]]:
    """The groups of values of one attribute that draw the same (the metric)."""
    by_svg: dict[str, set[str]] = collections.defaultdict(set)
    for value, svg in _renders(ptype, attr, param).items():
        by_svg[svg].add(value)
    return sorted((g for g in by_svg.values() if len(g) > 1), key=sorted)


def _lowest_y(svg: str) -> float:
    """The lowest point (the largest y) any path of the drawing reaches."""
    ys = []
    for d in re.findall(r'\sd="([^"]*)"', svg):
        nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", d)]
        ys += nums[1::2]
    return max(ys)


@pytest.mark.parametrize("case", DRAWN, ids=lambda c: f"{c[0]}-{c[1]}")
def test_each_value_of_a_drawn_attribute_draws_differently(case: tuple[str, str, str]) -> None:
    ptype, attr, param = case
    assert _identical_values(ptype, attr, param) == KNOWN_SAME.get((ptype, attr), [])


def test_the_values_that_share_a_drawing_are_values_the_rows_use() -> None:
    """A stale entry in KNOWN_SAME would hide a new identical pair behind its name."""
    used = {(p, a): {_attr(r, a) for r in ROWS if r.product_type == p} for p, a, _ in DRAWN}
    stale = [
        (key, sorted(group - used[key]))
        for key, groups in KNOWN_SAME.items()
        for group in groups
        if group - used[key]
    ]
    assert stale == []


@pytest.mark.parametrize(
    ("ptype", "order"),
    [("Slip", ["Mini", "Midi", "Full"]), ("Dressing Gown", ["Short", "Knee", "Full"])],
    ids=["Slip", "Dressing Gown"],
)
def test_a_longer_garment_hangs_lower(ptype: str, order: list[str]) -> None:
    """Two lengths that flare differently still draw as two renders, so the metric alone would
    pass a slip whose every length reaches the same hem; the hem itself must step down."""
    renders = _renders(ptype, "length", "length")
    assert set(renders) == set(order)
    hems = [_lowest_y(renders[v]) for v in order]
    assert hems == sorted(set(hems)), dict(zip(order, hems, strict=True))


def test_a_higher_denier_is_drawn_more_opaque() -> None:
    renders = _renders("Tights", "denier", "denier")
    ops = {}
    for denier, svg in renders.items():
        found = re.search(r'<g opacity="([\d.]+)"', svg)
        assert found, f"a {denier} denier drawing states no opacity"
        ops[int(denier)] = float(found.group(1))
    ordered = [ops[d] for d in sorted(ops)]
    assert ordered == sorted(set(ordered)), ops


# --- the textured drawings (gen#1200) ---------------------------------------------------------

WHITE_ON_RED = kit.Fill("solid", "#cc2222", "#ffffff", "#ffffff")
FILLS = {"red": WHITE_ON_RED, "pale": kit.Fill("solid", "#f4efe6", "#222222", "#ffffff")}
#: form -> the digest of its outlines, for :func:`test_a_form_keeps_the_drawing_that_was_looked_at`.
FORMS = Path(__file__).parent / "data" / "underwear_forms_1200.json"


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
    assert read(record("Lace Bra"))["fabric"] == "lace"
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


def _forms() -> dict[str, tuple[str, dict[str, str], str]]:
    """name -> (shape, params, the part a title names): every form the catalog's rows can state."""
    out: dict[str, tuple[str, dict[str, str], str]] = {}

    def add(shape: str, params: dict[str, str], part: str = "") -> None:
        told = " ".join(f"{k}={v}" for k, v in sorted(params.items()))
        out[f"{shape} {told} {part}".strip()] = (shape, params, part)

    for kind in sorted({*kit_textured_bras.KINDS, "sports"}):
        add("bra", {"kind": kind})
        add("bra", {"kind": kind, "fabric": "lace", "wired": "yes"})
    for _, fabric in underwear_looks.BRA_FABRICS:
        add("bra", {"kind": "full_cup", "fabric": fabric})
    add("bra", {"kind": "sports", "zip": "yes"})
    for part in ("bow", "straps"):
        for kind in ("strapless", "sports", "plunge", "front_fastening"):
            add("bra", {"kind": kind}, part)
    for row in ROWS:
        params = dict(row.params)
        add(row.shape, params)
        if row.shape == "knickers":
            add(row.shape, params | {"look": "everyday pants"})
            add(row.shape, params | {"flat": "yes"})
            add(row.shape, params | {"flat": "yes", "look": "everyday pants"})
        for fabric in ("cotton", "modal", "seamless") if row.shape in ("knickers", "vest") else ():
            add(row.shape, params | {"fabric": fabric})
            if row.shape == "knickers":
                add(row.shape, params | {"fabric": fabric, "look": "everyday pants"})
    for fabric in ("satin", "fleece", "waffle", "towelling"):
        add("dressing_gown", {"fabric": fabric})
    add("dressing_gown", {}, "hem")
    add("dressing_gown", {"style": "poncho", "fabric": "towelling"})
    for shape, params in (
        ("dressing_gown", {"hood": "yes", "belt": "no"}),
        ("shapewear", {"type": "high_waisted_brief"}),
    ):
        add(shape, params, "straps")
    return out


def _digest(shape: str, params: dict[str, str], part: str, fill: kit.Fill) -> str:
    """The outlines, marks and opacities a form draws; not its colors, which a fill sets."""
    if part:
        fill = dataclasses.replace(fill, detail=(part, "#2255cc"))
    draw = textured_looks.drawing(params) or kit.shapes()[shape]
    drawn = "".join(kit._drawn(draw, fill.base, fill, None, params))
    held = re.findall(r'\s(?:d|c?[xy]|r|class|[a-z-]*opacity|stroke-width)="[^"]*"', drawn)
    assert len(held) > 20, (shape, params)
    return hashlib.sha256("".join(held).encode()).hexdigest()[:10]


def _digests() -> dict[str, str]:
    return {
        f"{name} / {color}": _digest(*form, fill)
        for name, form in _forms().items()
        for color, fill in FILLS.items()
    }


def test_a_form_keeps_the_drawing_that_was_looked_at() -> None:
    """A changed digest is a changed picture: look at it, then write :func:`_digests` to FORMS."""
    pinned, drawn = json.loads(FORMS.read_text()), _digests()
    assert set(pinned) == set(drawn)
    assert [name for name in sorted(pinned) if pinned[name] != drawn[name]] == []


@pytest.mark.parametrize(("color", "lighter"), [("red", True), ("pale", False)])
def test_seams_and_the_inside_of_a_waist_are_shades_of_the_cloth(color: str, lighter: bool) -> None:
    def light(shade: str) -> int:
        return sum(int(shade[i : i + 2], 16) for i in (1, 3, 5))

    fill = FILLS[color]
    for shade in (kit_textured_underwear.seam(fill), kit_textured_underwear.inside(fill)):
        assert (light(shade) > light(fill.base)) is lighter


def test_a_look_and_a_records_own_words_are_both_params_of_the_drawing() -> None:
    rec = {
        "product_type": "Pants",
        "drawing": {"shape": "knickers"},
        "attributes": [{"key": "fabric", "value": "Modal"}],
    }
    assert textured_looks.params(rec) == {"look": "everyday pants", "fabric": "modal"}


def test_the_light_over_a_named_part_is_drawn_again_over_its_color() -> None:
    fill = kit.Fill("solid", "#ffffff", "#000000", "#ffffff", detail=("cups", "#cc2222"))
    svg = kit.render("bra", fill, params={"kind": "plunge"})
    colored = svg[svg.index('data-part="cups"') :]
    over = colored.count('class="part-cups-over"')
    assert over and svg.count('class="part-cups-over"') == 2 * over
    assert 'class="part-band-over"' not in colored


def test_a_pack_of_two_turns_each_way_by_half_a_step() -> None:
    fan = pack_copies.FANS["knickers"]
    assert pack_copies.turns(2, fan) == [-fan.step / 2, fan.step / 2]
    assert pack_copies.turns(7, fan)[-1] == fan.sweep / 2


def _outline(shape: str, params: dict[str, str]) -> tuple[float, float, float, float]:
    """(x0, y0, x1, y1) of the points of the paths a garment's cloth is painted on."""
    fill = FILLS["red"]
    drawn = "".join(kit._drawn(kit.shapes()[shape], fill.base, fill, None, params))
    cloth = re.findall(rf'<path d="([^"]+)" fill="{fill.base}"', drawn)
    assert cloth
    points = [
        (float(x), float(y)) for d in cloth for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)
    ]
    xs, ys = zip(*points, strict=True)
    return min(xs), min(ys), max(xs), max(ys)


@pytest.mark.parametrize(
    ("shape", "params", "least"),
    [
        ("tights", {}, 1.6),  # feet turned out; the legs themselves are over three waists long
        ("slip", {"length": "mini"}, 1.1),
        ("slip", {"length": "midi"}, 1.3),
        ("slip", {"length": "full"}, 1.5),
        ("shapewear", {"type": "bodysuit"}, 1.4),
        ("shapewear", {"type": "bra_friendly"}, 1.4),
    ],
    ids=lambda v: str(v),
)
def test_a_long_garment_is_never_squashed_to_fill_the_sheet(
    shape: str, params: dict[str, str], least: float
) -> None:
    x0, y0, x1, y1 = _outline(shape, params)
    assert (y1 - y0) / (x1 - x0) >= least


def _markup(params: dict[str, str]) -> str:
    fill = FILLS["pale"]
    return "".join(kit._drawn(kit.shapes()["dressing_gown"], fill.base, fill, None, params))


def test_a_hood_is_up_and_a_poncho_has_one_but_no_sleeves_and_no_belt() -> None:
    hooded, plain = _markup({"hood": "yes"}), _markup({"hood": "no"})
    poncho = _markup({"hood": "yes", "belt": "no", "style": "poncho"})
    assert [m.count('<g class="hood">') for m in (hooded, plain, poncho)] == [1, 0, 1]
    assert [m.count('<g class="sleeve">') for m in (hooded, plain, poncho)] == [2, 2, 0]
    assert 'class="belt"' in hooded and 'class="belt"' not in poncho
    # the hood stands above the shoulders, where the body of the gown begins
    body = re.search(r"</g><path[^>]*>.*?<path d=\"M[\d.]+,(\d+) L", hooded)
    assert body and int(body[1]) >= 100


def test_only_a_gown_that_says_it_is_a_poncho_is_drawn_as_one() -> None:
    gown = {"product_type": "Dressing Gown", "drawing": {"shape": "dressing_gown"}}
    assert underwear_looks.params(gown | {"title": "Kids Towel Poncho"}) == {"style": "poncho"}
    assert underwear_looks.params(gown | {"title": "Kids Towel Robe"}) == {}
