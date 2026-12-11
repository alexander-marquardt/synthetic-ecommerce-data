"""One product per picture (gen#1023): a derived style that draws the picture an earlier derived
style of its brand and range draws (:func:`scale_measures.range_key`) is not a product of its own.
It is folded into that product, as Amazon lists "Wi-Fi | Zigbee" as options on one listing.

:func:`fold` makes the folded product, or says the two cannot be one:

- they differ only in plain attribute values: no value with a unit, no color or size key, and no
  key their SKUs already carry (a shoe's ``upper_material``) unless an earlier fold put it there;
- each key they differ in becomes an option on every SKU, the host's value on the host's SKUs and
  the style's value on the style's. The product attribute lists every value, as a shoe's
  ``upper_material`` does, in the order the SKUs carry them;
- the title drops the host's value of each newly folded key, and so does the description (a
  sentence the value was the point of goes: "Scented with lavender."); neither names
  any value of a folded key (``said``, every value the catalogue gives that key), so no text
  states one option of a product that sells several, and no option value holds a comma;
- each SKU keeps its own style's price, so ``price`` (the cheapest SKU's), ``price_min`` and
  ``price_max`` follow, and a host on sale restates its ``discount_pct`` from its new price;
- the host's SKUs keep their ids, so a smaller build's SKUs stay in a larger one (gen#626); a
  folded SKU's id is a hash of the host's id and its axes (:func:`stable_ids.sku_id`);
- the host keeps its drawing, rating and sales: the folded style's SKUs draw the same picture,
  each in its own color.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Mapping, Set
from typing import Any

from synthetic_ecommerce_data.domains.retail import stable_ids
from synthetic_ecommerce_data.domains.retail.export import OPTIONS
from synthetic_ecommerce_data.domains.retail.facet_leaves import BRA_KEYS, is_textile
from synthetic_ecommerce_data.domains.retail.variants import SIZE_KEYS

#: The fields two styles of one range and picture may differ in and still be one product. Any
#: other (a category path, an audience, a size run) keeps them two.
OWN_FIELDS = frozenset(
    {
        "product_id", "title", "description", "attributes", "skus", "sku_count", "price",
        "price_min", "price_max", "color_options", "drawing", "rating", "review_count",
        "sold_last_5_days", "was_price", "discount_pct", "promotion",
    }
)  # fmt: skip


def _values(rec: dict[str, Any], key: str) -> list[str]:
    return [str(a["value"]) for a in rec["attributes"] if a["key"] == key]


def _drop(title: str, value: str) -> str:
    """``title`` without the whole word or phrase ``value`` (and a comma after it)."""
    pattern = rf"(?<![\w-]){re.escape(value)}(?![\w-]),?\s*"
    return re.sub(r"\s{2,}", " ", re.sub(pattern, "", title, count=1, flags=re.I)).strip()


#: Words that close a phrase: a value one of these (or a stop) follows is the phrase's noun
#: ("in soft cotton with a lining"), so its sentence goes rather than read "in soft with".
_FUNCTION_WORDS = (
    "with|in|of|and|or|by|for|to|the|a|an|that|which|on|from|so|is|are|at|as|but|it|its|this"
)
_CLOSES = re.compile(rf"^(?:[.,;:!?]|(?:{_FUNCTION_WORDS})\b)", re.I)
_DANGLING = re.compile(rf"\b(?:{_FUNCTION_WORDS})[\s.!?]*$", re.I)


def _untell(text: str, value: str) -> str:
    """``text`` without the first mention of ``value``: a word that describes the next one goes
    and its article follows that word ("An easy clean folding chair" -> "A folding chair"); a
    sentence the value is a noun of ("Scented with lavender.", "A shade in soft cotton with a
    lining.") goes whole."""
    parts = re.split(r"(?<=[.!?])\s+", text)
    for i, sentence in enumerate(parts):
        m = re.search(rf"(?<![\w-]){re.escape(value)}(?![\w-])", sentence, flags=re.I)
        if m is None:
            continue
        if _CLOSES.search(sentence[m.end() :].lstrip()):
            del parts[i]
            break
        head, tail = sentence[: m.start()], re.sub(r"^,?\s*", "", sentence[m.end() :])
        article = re.search(r"\b(an?)\s+$", head, flags=re.I)
        if article and tail[:1].isalpha():
            a = "an" if tail[0].lower() in "aeiou" else "a"
            a = a.capitalize() if article.group(1)[0].isupper() else a
            head = f"{head[: article.start()]}{a} "
        if not head.strip():
            tail = tail[:1].upper() + tail[1:]
        cut = re.sub(r"\s{2,}", " ", head + tail).strip()
        if not cut.strip(".!? ") or _DANGLING.search(cut):
            del parts[i]
        else:
            parts[i] = cut
        break
    return " ".join(parts)


#: Keys the facet leaves rewrite (gen#187): a fabric is moved to the shopper's closed list and
#: a leg fit or bra style is read off the leaf, so a value folded into one would be rewritten
#: or dropped. A style that differs in one of them stays its own product.
LEAF_KEYS = frozenset(
    {"fabric", "shade_material", "leg_fit", "leg_style", "bra_style", *BRA_KEYS}
)


def _named(title: str, value: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(value)}(?![\w-])", title, flags=re.I) is not None


def _foldable(
    key: str, entries: list[dict[str, Any]], carried: set[str], textile: bool = False
) -> bool:
    """A plain value: no unit, not a color or size, not a key the SKUs carry, and stated under
    its own key when :data:`export.OPTIONS` names it."""
    if key == "color" or key in SIZE_KEYS or key in carried or key in LEAF_KEYS:
        return False
    if textile and key == "material":  # a garment's material names its fabrics
        return False
    if any("unit_code" in e or "value_canonical" in e for e in entries):
        return False
    return key not in OPTIONS or (OPTIONS[key][0] == key and OPTIONS[key][2] is None)


def _differences(
    host: dict[str, Any], made: dict[str, Any], folded: frozenset[str]
) -> dict[str, str] | None:
    """Key -> ``made``'s value for each option the fold gives the SKUs, or None when the two
    cannot be one product."""
    if host["product_type"] != made["product_type"]:
        return None
    if any(host.get(f) != made.get(f) for f in (host.keys() | made.keys()) - OWN_FIELDS):
        return None
    keys = {a["key"] for a in host["attributes"]}
    if keys != {a["key"] for a in made["attributes"]} or bool(host.get("color_options")) != bool(
        made.get("color_options")
    ):
        return None
    carried = {k for s in [*host["skus"], *made["skus"]] for k in s} - folded
    options: dict[str, str] = {}
    new = False
    for key in sorted(keys):
        mine, theirs = _values(host, key), _values(made, key)
        if key not in folded and mine == theirs:
            continue
        entries = [a for a in [*host["attributes"], *made["attributes"]] if a["key"] == key]
        if len(theirs) != 1 or (key not in folded and len(mine) != 1):
            return None
        if not _foldable(key, entries, carried, is_textile(host)):
            return None
        new = new or theirs[0] not in mine
        options[key] = theirs[0]
    return options if new else None


def fold(
    host: dict[str, Any],
    made: dict[str, Any],
    folded: frozenset[str],
    said: Mapping[str, Set[str]] | None = None,
) -> tuple[dict[str, Any], frozenset[str]] | None:
    """``host`` with ``made``'s SKUs as options of it, and the keys its SKUs now vary in; None
    when they differ in anything but plain attribute values. ``folded`` is the keys earlier folds
    into ``host`` gave its SKUs; ``said`` is key -> every value the catalogue gives it. Neither
    record is changed."""
    options = _differences(host, made, folded)
    if options is None:
        return None
    out = copy.deepcopy(host)
    fresh = {k: _values(host, k)[0] for k in options if k not in folded}
    for s in out["skus"]:
        s.update({k: v for k, v in fresh.items() if k not in s})
    for s in made["skus"]:
        row = {k: v for k, v in s.items() if k != "sku"} | options
        out["skus"].append({"sku": stable_ids.sku_id(host["product_id"], row), **row})
    try:
        stable_ids.check_skus(host["product_id"], out["skus"])
    except stable_ids.IdCollision:
        return None
    for key, value in options.items():
        if value in _values(out, key):
            continue
        at = max(i for i, a in enumerate(out["attributes"]) if a["key"] == key)
        entry = next(a for a in made["attributes"] if a["key"] == key)
        out["attributes"].insert(at + 1, copy.deepcopy(entry))
    for value in fresh.values():
        out["title"] = _drop(out["title"], value)
        for _ in range(3):
            if "description" in out and _named(out["description"], value):
                out["description"] = _untell(out["description"], value)
    if "description" in host and not out["description"]:
        return None
    values = {v for k in options for v in _values(out, k)}
    words = values | {v for k in options for v in (said or {}).get(k, ())}
    text = f"{out['title']} {out.get('description', '')}"
    if any("," in v for v in values) or any(_named(text, w) for w in words):
        return None
    _merge_colors(out, made)
    prices = [s["price"] for s in out["skus"]]
    if "was_price" in out and max(prices) >= out["was_price"]:
        return None  # a reduced product's SKUs all sit under its was-price (gen#359)
    out["price"], out["sku_count"] = min(prices), len(out["skus"])
    if "price_min" in out:
        out["price_min"], out["price_max"] = min(prices), max(prices)
    if "was_price" in out and "discount_pct" in out:
        out["discount_pct"] = round(100 * (out["was_price"] - out["price"]) / out["was_price"])
    return out, folded | frozenset(options)


def _merge_colors(out: dict[str, Any], made: dict[str, Any]) -> None:
    """``made``'s colors that ``out`` lacks join its swatches, each with the accent ``made`` drew
    it in, so its SKUs draw as they did."""
    have = {c["color"] for c in out.get("color_options", ())}
    drawing, theirs = out.get("drawing") or {}, made.get("drawing") or {}
    for swatch in made.get("color_options", ()):
        if swatch["color"] in have:
            continue
        out["color_options"].append(copy.deepcopy(swatch))
        accent = (theirs.get("accents") or {}).get(swatch["color"], theirs.get("accent"))
        if drawing and accent is not None and accent != drawing.get("accent"):
            drawing.setdefault("accents", {})[swatch["color"]] = accent


def own_style(rec: dict[str, Any], keys: Set[str]) -> dict[str, Any]:
    """``rec`` as the style it was before folds gave its SKUs ``keys``: the first value of each
    key, the SKUs that carry it (without the key, so their ids read as before), the colors those
    SKUs come in, and their cheapest price. The title stays as the fold left it."""
    if not keys:
        return rec
    first = {k: _values(rec, k)[0] for k in keys}
    out = copy.copy(rec)
    out["attributes"] = [
        a for a in rec["attributes"] if a["key"] not in keys or str(a["value"]) == first[a["key"]]
    ]
    out["skus"] = [
        {k: v for k, v in s.items() if k not in keys}
        for s in rec["skus"]
        if all(s.get(k) == v for k, v in first.items())
    ]
    mine = {s.get("color") for s in out["skus"]}
    theirs = {s.get("color") for s in rec["skus"]} - mine
    if "color_options" in rec:
        out["color_options"] = [c for c in rec["color_options"] if c["color"] not in theirs]
    out["sku_count"] = len(out["skus"])
    out["price"] = min(s["price"] for s in out["skus"])
    return out
