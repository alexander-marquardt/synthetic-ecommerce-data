"""Two products of one fresh-produce type draw visibly different fruit (gen#1311, slice 2).

Every product of one fruit drew one fixed figure, so the oranges of a grocery search for "orange"
differed only by their frame. Each product's fruit now takes a natural variation from a hash of
its id (``produce_variation``): shade, size, shape, leaf and stem, surface. These tests measure
the levers on the drawn fruit, not on the hash: a lever differs between two products when moving
it alone from one product's level to the other's changes the drawing.
"""

from __future__ import annotations

import colorsys
import dataclasses
import functools
import itertools
import re
import xml.etree.ElementTree as ET

import pytest

from synthetic_ecommerce_data.domains.retail import (
    grocery,
    image_release,
    kit_produce,
    kit_punnet,
)
from synthetic_ecommerce_data.domains.retail import produce_variation as pv

#: Product ids per produce type, in the build's own form, so a type has many pairs to measure.
PRODUCTS = 40
#: The levers two products of one type must differ in, and the share of pairs that must.
LEVERS_APART, PAIRS_APART = 3, 0.95
BASE = "#f2a14b"
#: Every produce type: a pile's fruit (an orange, a bag of grapes) and a punnet's produce.
TYPES = [("pile", f) for f in sorted(kit_produce.FRUIT)] + [
    ("punnet", p) for p in sorted(kit_punnet.PRODUCE)
]


def _drawn(kind: str, name: str, v: pv.Variation) -> str:
    if kind == "pile":
        return kit_produce.fruit_body(kit_produce.FRUIT[name][0], BASE, "gloss-t", v)
    return kit_punnet.item_body(name, v)


def _apart(kind: str, name: str, a: pv.Variation, b: pv.Variation) -> set[str]:
    """The levers whose move alone, from ``a``'s level to ``b``'s, changes ``a``'s drawing."""
    drawn = _drawn(kind, name, a)
    out = set()
    for lever, fields in pv.LEVERS.items():
        moved = dataclasses.replace(a, **{f: getattr(b, f) for f in fields})
        if _drawn(kind, name, moved) != drawn:
            out.add(lever)
    return out


@pytest.mark.parametrize(("kind", "name"), TYPES)
def test_two_products_of_one_type_differ_in_three_levers(kind: str, name: str) -> None:
    variations = [pv.of(f"GRC-{name[:3].upper()}-{i:04d}") for i in range(1, PRODUCTS + 1)]
    pairs = list(itertools.combinations(variations, 2))
    close = [len(_apart(kind, name, a, b)) for a, b in pairs]
    share = sum(n >= LEVERS_APART for n in close) / len(pairs)
    assert share >= PAIRS_APART, (name, round(share, 3), sorted(close)[:10])


@pytest.mark.parametrize(("kind", "name"), TYPES)
def test_every_produce_type_shows_at_least_four_levers(kind: str, name: str) -> None:
    """A type that showed only three levers would need every one apart on every pair."""
    shown: set[str] = set()
    variations = [pv.of(f"T-{i}") for i in range(12)]
    for a, b in itertools.combinations(variations, 2):
        shown |= _apart(kind, name, a, b)
    assert len(shown) >= 4, (name, sorted(shown))
    assert {"shade", "size", "shape"} <= shown, (name, sorted(shown))


def _hls(color: str) -> tuple[float, float, float]:
    return colorsys.rgb_to_hls(*(int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)))


_MATRIX = re.compile(r'^<g transform="matrix\(([^)]*)\)">')


def test_every_lever_stays_within_its_natural_range() -> None:
    base_h, base_l, _ = _hls(BASE)
    leaves = set()
    for i in range(400):
        v = pv.of(f"GRC-ORA-{i:04d}")
        drawn = _drawn("pile", "orange", v)
        paint = pv.shade(BASE, v)
        assert f'fill="{paint}"' in drawn
        h, lum, _ = _hls(paint)
        turn = (h - base_h + 0.5) % 1.0 - 0.5
        assert abs(turn * 360) <= 10.5, (v, paint)  # yellow-orange to deep red-orange
        assert abs(lum - base_l) <= 0.065, (v, paint)
        a, _, c, d, _, _ = (float(x) for x in _MATRIX.match(drawn)[1].split())
        # the smallest size is the motif's figure; the largest 1.08 / 0.92 of it, then squashed
        assert min(a, d) >= 1 - 1e-3 and max(a, d) <= 1.08 / 0.92 / 0.92 + 1e-3, v
        assert min(a, d) / max(a, d) >= 0.92 - 1e-3, v  # a squash of 0.92 to 1.0 on one axis
        assert abs(c / a) <= 0.053 + 1e-3, v  # a lean of at most 3 degrees
        assert 0.7 <= v.leaf_size <= 1.0 and 0 <= v.leaf_turn <= 24 and abs(v.stem_lean) <= 10
        assert drawn.count('class="leaf"') == v.leaves
        leaves.add(v.leaves)
        assert all(abs(x) <= 12 for x in v.shine)
    assert leaves == {0, 1, 2}


@functools.cache
def _produce() -> tuple[tuple[dict, dict], ...]:
    return tuple(
        (rec, sku)
        for rec in grocery.build(1200)
        if rec["drawing"]["shape"] in ("produce_pile", "punnet")
        for sku in rec["skus"]
    )


def _fruit(svg: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The first fruit's shade and surface: the paints of its varied body and where its specks
    and highlight moved. A hand, a bunch or a heap draws its fruit at the motif's own size, shape
    and stem (``kit_produce.arranged``), so a Single banana and a 1kg hand differ there only."""
    fruit = next(el for el in ET.fromstring(svg).iter() if el.get("class") == "fruit")
    body = next(el for el in fruit.iter() if el.get("transform", "").startswith("matrix"))
    paints = tuple(sorted({el.get("fill") for el in body.iter() if el.get("fill")} - {"none"}))
    moves = tuple(
        el.get("transform") for el in body.iter() if el.get("transform", "").startswith("translate")
    )
    return tuple(re.sub(r"gloss-\w+", "gloss", p) for p in paints), moves


def test_every_sku_of_a_product_draws_the_products_own_fruit() -> None:
    by_product: dict[str, set[tuple]] = {}
    for rec, sku in _produce():
        svg = image_release.render(rec, sku).decode()
        by_product.setdefault(rec["product_id"], set()).add(_fruit(svg))
    assert len(by_product) > 20
    assert {pid: len(f) for pid, f in by_product.items() if len(f) > 1} == {}


def test_the_builds_oranges_apples_and_lemons_are_each_their_own() -> None:
    """The grocery build's own products of one type, two by two, differ in three levers."""
    by_type: dict[tuple[str, str], list[str]] = {}
    for rec, _ in _produce():
        params = rec["drawing"]["params"]
        kind = "pile" if rec["drawing"]["shape"] == "produce_pile" else "punnet"
        name = params.get("fruit") or params.get("produce", "strawberry")
        ids = by_type.setdefault((kind, name), [])
        if rec["product_id"] not in ids:
            ids.append(rec["product_id"])
    assert {("pile", "orange"), ("pile", "apple"), ("pile", "lemon")} <= set(by_type)
    for (kind, name), ids in by_type.items():
        for a, b in itertools.combinations(ids, 2):
            apart = _apart(kind, name, pv.of(a), pv.of(b))
            assert len(apart) >= LEVERS_APART, (name, a, b, sorted(apart))
