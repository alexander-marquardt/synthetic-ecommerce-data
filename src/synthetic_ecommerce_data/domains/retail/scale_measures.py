"""The prices of a derived style and the measures of a build (:mod:`scale`)."""

from __future__ import annotations

import collections
import json
import random
from typing import Any

from synthetic_ecommerce_data.core.standard import words
from synthetic_ecommerce_data.domains.retail import film_emblems, grocery, orientation
from synthetic_ecommerce_data.domains.retail.export import colorway_drawing, drawing_spec, image_id
from synthetic_ecommerce_data.domains.retail.scale_text import (
    _department,
    _line,
    _words,
    clone_key,
)


def coverage(recs: list[dict]) -> dict[str, Any]:
    """Styles, SKUs, products per leaf, attribute fill per type and the image counts."""
    per_leaf = collections.Counter(r["category_leaf"] for r in recs)
    sizes = sorted(per_leaf.values(), reverse=True)
    top = max(1, len(sizes) // 10)
    by_type: dict[str, list[dict]] = collections.defaultdict(list)
    for r in recs:
        by_type[r["product_type"]].append(r)
    fill = {}
    for ptype, rows in sorted(by_type.items()):
        keys = {a["key"] for r in rows for a in r["attributes"]}
        have = [{a["key"] for a in r["attributes"]} for r in rows]
        share = [sum(k in h for h in have) / len(rows) for k in keys]
        fill[ptype] = {"products": len(rows), "keys": len(keys),
                       "fill": round(sum(share) / len(share), 3) if share else 1.0}  # fmt: skip
    depts: dict[str, list[int]] = collections.defaultdict(list)
    for r in recs:
        depts[_department(r)].append(r["sku_count"])
    specs = {json.dumps(drawing_spec(r, s), sort_keys=True) for r in recs for s in r["skus"]}
    return {
        "styles": len(recs),
        "skus": sum(r["sku_count"] for r in recs),
        "skus_per_style_by_department": {
            d: {"styles": len(v), "skus": sum(v), "per_style": round(sum(v) / len(v), 1)}
            for d, v in sorted(depts.items())
        },
        "leaves": len(per_leaf),
        "products_per_leaf": dict(per_leaf.most_common()),
        "leaf_size": {
            "max": sizes[0],
            "median": sizes[len(sizes) // 2],
            "min": sizes[-1],
            "top_decile_share": round(sum(sizes[:top]) / len(recs), 3),
        },  # fmt: skip
        "attribute_fill": fill,
        "images": {
            "image_ids": len({image_id(r, s) for r in recs for s in r["skus"]}),
            "distinct_drawings": len(specs),
        },
    }


#: A derived style's price stays in [low * the leaf's cheapest template, high * its dearest].
PRICE_BAND = (0.75, 1.35)


#: A derived style's seeded spread around its template's price, before the band.
JITTER = (0.85, 1.2)

#: The price weight of a word in a value: a premium material costs more, a cheap one less.
#: A value's weight is the product of its words' (1.0 when none is listed). A weight states a
#: real price gap, never one only to draw two styles apart: price separates no picture
#: (:func:`picture_key`, gen#1023). Bone china's premium is on ``china``, as a dog's bone is no
#: plate, and enamel weighs as stoneware.
PREMIUM = {
    "cashmere": 1.6, "silk": 1.4, "goose": 1.3, "merino": 1.3, "leather": 1.3,
    "down": 1.25, "suede": 1.25, "wool": 1.2, "egyptian": 1.2, "velvet": 1.15,
    "linen": 1.15, "organic": 1.1, "canvas": 0.9, "faux": 0.85, "rubber": 0.85,
    "nylon": 0.85, "microfibre": 0.85, "synthetic": 0.8, "polyester": 0.8,
    "acrylic": 0.8, "hollowfibre": 0.8, "plastic": 0.8,
    "china": 1.6, "porcelain": 1.2, "melamine": 0.6,
}  # fmt: skip


def _weight(value: str) -> float:
    out = 1.0
    for w in words(value).split():
        out *= PREMIUM.get(w, 1.0)
    return out


def price_factor(changes: dict[str, tuple[str, str]]) -> float:
    """The price multiplier of attribute changes ``key -> (old, new)``: each new value's
    :data:`PREMIUM` weight over the old one's."""
    out = 1.0
    for old, new in changes.values():
        out *= _weight(new) / _weight(old)
    return out


def _step(price: float) -> float:
    return 0.05 if price < 5 else 0.5 if price < 20 else 1.0 if price < 100 else 5.0


def price_point(price: float, lo: float | None = None, hi: float | None = None) -> float:
    """``price`` on the nearest retail price point (5p under £5, 50p under £20, £1 under
    £100, then £5), moved one point inward when that leaves ``[lo, hi]``."""
    step = _step(price)
    n = round(price / step)
    if lo is not None and n * step < lo - 1e-9:
        n += 1
    if hi is not None and n * step > hi + 1e-9:
        n -= 1
    return round(max(n, 1) * step, 2)


def picture_key(rec: dict) -> tuple:
    """What a shopper sees of a product in its leaf (gen#1023): its hero SKU's drawing, with its
    brand's mark and its one angle. Neither its price nor its title is in it: two products that
    share it look like one product, whatever they cost and are called."""
    return (rec["category_leaf"], _hero(rec), rec["brand"], orientation.drawn_angle(rec))


def range_key(rec: dict) -> tuple:
    """A product's leaf, hero drawing, brand and range. Two products that share it differ in
    nothing the picture shows, and the angle alone does not make them two products (gen#1023)."""
    return (rec["category_leaf"], _hero(rec), rec["brand"], _line(rec))


def _hero(rec: dict) -> str:
    """The hero SKU's drawing as it is rendered. Not its ``drawing_spec``: that also holds the
    product's own color and its other colors' accents, which the hero's picture does not show."""
    drawn = colorway_drawing(rec, rec["skus"][0])
    return json.dumps([drawn, film_emblems.emblem_of_id(rec["product_id"])], sort_keys=True)


def picture_sharing(recs: list[dict], among: frozenset[str] | None = None) -> dict[str, Any]:
    """The products that share a picture with another product of their leaf: the same
    :func:`picture_key`, or the same :func:`range_key`. ``leaves`` holds each leaf that has any:
    its products, those that share, and their share. With ``among``, only the products whose ids
    it holds are counted, each against every product of ``recs`` (gen#1023: the WANDS share)."""
    keys = [(picture_key(r), range_key(r)) for r in recs]
    pictures = collections.Counter(picture for picture, _ in keys)
    ranges = collections.Counter(in_range for _, in_range in keys)
    styles: collections.Counter[str] = collections.Counter()
    sharing: collections.Counter[str] = collections.Counter()
    for rec, (picture, in_range) in zip(recs, keys, strict=True):
        if among is not None and rec["product_id"] not in among:
            continue
        styles[rec["category_leaf"]] += 1
        sharing[rec["category_leaf"]] += pictures[picture] > 1 or ranges[in_range] > 1
    shared = sum(sharing.values())
    counted = sum(styles.values())
    return {
        "styles": counted,
        "sharing": shared,
        "share": round(shared / counted, 4) if counted else 0.0,
        "largest_group": max([*pictures.values(), *ranges.values()], default=0),
        "leaves": {
            leaf: {"styles": styles[leaf], "sharing": n, "share": round(n / styles[leaf], 4)}
            for leaf, n in sorted(sharing.items())
            if n
        },
    }


def prices_per_leaf(recs: list[dict]) -> dict[str, Any]:
    """Distinct style prices per leaf: each leaf's count, then the min and the median."""
    prices: dict[str, set[float]] = collections.defaultdict(set)
    for r in recs:
        prices[r["category_leaf"]].add(r["price"])
    counts = sorted(len(v) for v in prices.values())
    return {
        "distinct": {leaf: len(v) for leaf, v in sorted(prices.items())},
        "min": counts[0],
        "median": counts[len(counts) // 2],
    }


def single_sku_kinds(recs: list[dict]) -> dict[str, dict[str, int]]:
    """The product types where most products have one SKU although one of them has two colors
    or sizes, so the axis exists: kind -> its one-SKU products and its products (#851)."""
    single: collections.Counter[str] = collections.Counter()
    total: collections.Counter[str] = collections.Counter()
    axis: set[str] = set()
    for r in recs:
        kind = r["product_type"]
        total[kind] += 1
        single[kind] += r["sku_count"] == 1
        sizes = (r.get("size_options") or {}).values()
        if len(r.get("color_options") or ()) > 1 or any(len(v) > 1 for v in sizes):
            axis.add(kind)
    return {
        kind: {"single": single[kind], "products": total[kind]}
        for kind in sorted(axis)
        if single[kind] * 2 > total[kind]
    }


#: The word overlap (Jaccard, over brand and title) at which two same-leaf listings read as one.
NEAR_DUPLICATE_JACCARD = grocery.NEAR_DUPLICATE_JACCARD


def listing_tokens(rec: dict) -> frozenset[str]:
    """The words a shopper and the index read on a listing: the brand and the title."""
    return frozenset(_words(f"{rec['brand']} {rec['title']}").split())


def distinctness(
    recs: list[dict], sample: int = 500, seed: int = 0, jaccard: float = NEAR_DUPLICATE_JACCARD
) -> dict[str, Any]:
    """Duplicate titles and clones over all styles (excess copies: a pair is 1), and on a
    seeded sample the share of styles with a same-leaf listing at ``jaccard`` or above."""
    titles = collections.Counter(r["title"] for r in recs)
    clones = collections.Counter(clone_key(r) for r in recs)
    by_leaf: dict[str, list[tuple[int, frozenset[str]]]] = collections.defaultdict(list)
    for i, r in enumerate(recs):
        by_leaf[r["category_leaf"]].append((i, listing_tokens(r)))
    picked = random.Random(seed).sample(range(len(recs)), min(sample, len(recs)))
    near = 0
    for i in picked:
        mine = listing_tokens(recs[i])
        for j, other in by_leaf[recs[i]["category_leaf"]]:
            if j != i and len(mine & other) / len(mine | other) >= jaccard:
                near += 1
                break
    n = len(recs)
    dup = sum(c - 1 for c in titles.values())
    clone = sum(c - 1 for c in clones.values())
    return {
        "duplicate_titles": dup,
        "duplicate_title_rate": round(dup / n, 4),
        "clones": clone,
        "clone_rate": round(clone / n, 4),
        "near_duplicate_rate": round(near / len(picked), 4),
        "near_duplicate_sample": len(picked),
        "near_duplicate_jaccard": jaccard,
    }
