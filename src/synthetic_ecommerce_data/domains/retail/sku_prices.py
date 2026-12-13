"""A derived style's SKUs priced by variant, where real ranges price by variant (gen#1023).

A different price does not make a different product (the maintainer, 2026-11-15: "Jeans of a
particular type and from a particular brand might have one price in blue and another price in
green"), so price varies between the SKUs of one product. A derived style takes its template's
SKUs at its own price ratio (:func:`scale.derive`). When those SKUs would all share one price,
:func:`vary` prices some variants above the rest:

- **color**: a color other than the hero costs more in a seeded :data:`COLOR_SHARE` of cases,
  by :data:`COLOR_PREMIUM`; a premium finish (:data:`FINISH_WORDS`: gold, brass, patent, ...)
  always does, by :data:`FINISH_PREMIUM`;
- **size**: in :data:`SIZE_DEPARTMENTS`, a seeded :data:`SIZE_SHARE` of styles with a run of at
  least :data:`MIN_RUN` sizes charge :data:`SIZE_PREMIUM` for the top quarter of the run (a
  numeric run ranked by number, else in first-SKU order). A bra run (band and cup, ``34DD``)
  charges by cup, as real ranges price their fuller cups: the top quarter of its cups in every
  band, so two cups of one band never split around a cut (a run of one cup charges its top
  bands). A waist ranks before an inside leg, so trousers charge for large waists.

A beauty shade, and anything in :data:`ONE_PRICE_DEPARTMENTS`, stays at one price, as real
lipstick and foundation lines sell their shades. SKUs that already differ in price keep their
prices, and the hero color's smallest size never takes a premium, so the style's ``price`` (its
cheapest SKU) is the one the build drew. Each draw is a hash of the style id and the variant
(:func:`stable_ids.unit`), so a style prices the same whenever it is drawn (gen#626).
Authored rows keep their authored prices.

:func:`one_price` measures what is left: the multi-SKU products whose SKUs share one price,
reported as ``ceiling.sku_prices`` by :mod:`retail_figures`.
"""

from __future__ import annotations

import math
import re
from typing import Any

from synthetic_ecommerce_data.core.size_charts import BRA_CUPS
from synthetic_ecommerce_data.domains.retail.scale_measures import _step, price_point
from synthetic_ecommerce_data.domains.retail.stable_ids import unit
from synthetic_ecommerce_data.domains.retail.variants import SIZE_KEYS

__all__ = ["one_price", "price_point", "vary"]

#: Departments whose variants sell at one price: beauty shades, and food.
ONE_PRICE_DEPARTMENTS = frozenset({"Beauty", "Food & Drink"})
#: Departments that charge more for the top of a size run (plus sizes, larger cups).
SIZE_DEPARTMENTS = frozenset({"Clothing", "Lingerie & Nightwear"})
#: The chance a color other than the hero costs more, and its premium's range.
COLOR_SHARE = 0.35
COLOR_PREMIUM = (0.05, 0.15)
#: Words of a color or finish that always costs more than the hero, and its premium's range.
FINISH_WORDS = frozenset(
    {"gold", "brass", "copper", "chrome", "bronze", "platinum", "patent", "suede", "metallic"}
)
FINISH_PREMIUM = (0.12, 0.25)
#: The share of styles in :data:`SIZE_DEPARTMENTS` that charge for their top sizes.
SIZE_SHARE = 0.5
SIZE_PREMIUM = (0.06, 0.12)
#: The shortest size run that has a top quarter to charge for.
MIN_RUN = 4
#: A band-and-cup size, ``34DD`` (UK), ``75E`` (EU) or ``34DDD`` (US).
BRA_SIZE = re.compile(r"^(\d{2,3})([A-Z]{1,3})$")
#: Each size key's cup ladder, smallest cup first: the EU and US keys read their own column.
_CUP_COLUMN = {"size_eu": 1, "size_us": 2}
#: The size keys in the order a style's run is chosen: a waist before an inside leg.
_RUN_KEYS = tuple(k for k in SIZE_KEYS if k != "inside_leg") + ("inside_leg",)


def _draw(lo_hi: tuple[float, float], *parts: Any) -> float:
    lo, hi = lo_hi
    return lo + (hi - lo) * unit(*parts)


def _color_premium(pid: str, color: str) -> float:
    if set(color.lower().split()) & FINISH_WORDS:
        return _draw(FINISH_PREMIUM, pid, "finish premium", color)
    if unit(pid, "color share", color) <= COLOR_SHARE:
        return _draw(COLOR_PREMIUM, pid, "color premium", color)
    return 0.0


def _rank(values: list[str]) -> list[str]:
    try:
        return sorted(values, key=float)
    except ValueError:
        return values


def _top_bra_sizes(key: str, run: list[str]) -> frozenset[str] | None:
    """The top quarter of a band-and-cup run's cups in every band, or of its bands if it has one
    cup; ``None`` when the run is not band and cup."""
    ladder = [row[_CUP_COLUMN.get(key, 0)] for row in BRA_CUPS]
    parsed = [BRA_SIZE.match(v) for v in run]
    if not all(m and m.group(2) in ladder for m in parsed):
        return None
    pairs = [(int(m.group(1)), m.group(2)) for m in parsed if m]
    cups = sorted({c for _, c in pairs}, key=ladder.index)
    if len(cups) > 1:
        top_cups = set(cups[-math.ceil(len(cups) / 4) :])
        return frozenset(v for v, (_, c) in zip(run, pairs, strict=True) if c in top_cups)
    bands = sorted({b for b, _ in pairs})
    top_bands = set(bands[-math.ceil(len(bands) / 4) :])
    return frozenset(v for v, (b, _) in zip(run, pairs, strict=True) if b in top_bands)


def _top_sizes(pid: str, skus: list[dict[str, Any]]) -> tuple[str | None, frozenset[str]]:
    """The size key and the sizes at the top of its run that cost more, if this style charges."""
    if unit(pid, "size share") > SIZE_SHARE:
        return None, frozenset()
    for key in _RUN_KEYS:
        run: list[str] = []
        for s in skus:
            if key in s and str(s[key]) not in run:
                run.append(str(s[key]))
        if len(run) >= MIN_RUN:
            bra = _top_bra_sizes(key, run)
            if bra is not None:
                return key, bra
            return key, frozenset(_rank(run)[-math.ceil(len(run) / 4) :])
    return None, frozenset()


def vary(pid: str, department: str, skus: list[dict[str, Any]]) -> None:
    """Price the variants of the derived style ``pid`` in place, when its SKUs share one price."""
    if department in ONE_PRICE_DEPARTMENTS or len({s["price"] for s in skus}) != 1:
        return
    hero = skus[0].get("color")
    key, top = _top_sizes(pid, skus) if department in SIZE_DEPARTMENTS else (None, frozenset())
    size_premium = _draw(SIZE_PREMIUM, pid, "size premium")
    for s in skus:
        base = s["price"]
        factor = 1.0
        if "color" in s and s["color"] != hero:
            factor *= 1 + _color_premium(pid, s["color"])
        if key and str(s.get(key)) in top:
            factor *= 1 + size_premium
        if factor > 1.0:
            s["price"] = max(price_point(base * factor), round(base + _step(base), 2))


def one_price(recs: list[dict[str, Any]]) -> dict[str, int]:
    """The products with more than one SKU, and those of them whose SKUs share one price."""
    multi = [r for r in recs if len(r["skus"]) > 1]
    return {
        "multi_sku": len(multi),
        "one_price": sum(len({s["price"] for s in r["skus"]}) == 1 for r in multi),
    }
