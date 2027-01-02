"""Bras and underwear are drawn textured and fill half the product area, or a named floor (#1200).

Every picture of the nine types, at every pack sold, is rendered on the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``).
``test_retail_underwear_drawn_values_245.py`` holds what each drawing shows, on no built catalog.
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

from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale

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
#: The least a picture covers of the product area where the garment's true outline cannot reach
#: half: (shape, what its drawing is) -> its named floor. Drawn at half, a slip was as short and
#: wide as a camisole and a bodysuit as wide as it is long, and neither read as itself.
FLOORS = {
    ("slip", "mini"): 0.45,
    ("slip", "midi"): 0.39,
    ("slip", "full"): 0.35,
    ("shapewear", "bodysuit"): 0.39,
    ("shapewear", "bra_friendly"): 0.38,
}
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


def _floor(rec: dict) -> float:
    params = rec["drawing"].get("params") or {}
    return FLOORS.get((rec["drawing"]["shape"], params.get("length", params.get("type", ""))), 0.5)


def _plain(rec: dict, sku: dict) -> bytes:
    return image_release.render(rec, sku, styled=False)


def test_every_type_and_pack_the_catalog_sells_is_measured() -> None:
    types = {ptype for ptype, _ in FEWEST}
    assert {(t, pack) for t in types for pack in _pictures(t)} == set(FEWEST)


@pytest.mark.parametrize("sold", FEWEST, ids=lambda s: f"{s[0]}-{s[1]}")
def test_every_picture_is_textured_and_fills_its_share_of_the_product_area(
    sold: tuple[str, int],
) -> None:
    pairs = _pictures(sold[0])[sold[1]]
    assert len(pairs) >= FEWEST[sold]
    short: list[tuple[str, object]] = []
    for rec, sku in pairs:
        svg = _plain(rec, sku)
        got = pf.measure(svg, pf.TURN_AREA)
        if got.cover < _floor(rec) or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], got))
        if sold[1] > 1 and svg.count(b'class="pack-copy"') != sold[1]:
            short.append((sku["sku"], "does not draw its count"))
    assert short == [], f"{len(short)} of {len(pairs)} {sold}: {short[:3]}"


def test_only_slips_and_bodysuits_have_a_floor_under_half() -> None:
    low = {
        rec["product_type"] for t, _ in FEWEST for rec, _ in _pictures(t)[1] if _floor(rec) < 0.5
    }
    assert low == {"Slip", "Shapewear"}
    assert min(FLOORS.values()) >= 0.35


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
