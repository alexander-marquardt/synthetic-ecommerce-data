"""Size-scaled drawings: one image per rung of a product's size ladder (gen#339, gen#719).

Every size of a color used to share one drawing, so a product's sizes showed the same image
repeated. A product with more than one size now draws each size at its own scale: symbolic, not
true to dimension, so S is visibly smaller than M, and a 50 cm frame than a 58 cm one.

- THE SCALE is the size's rank in the product's OWN ladder (the distinct primary sizes of its
  SKUs, smallest first), stepped evenly from :data:`BOTTOM` (the smallest) to :data:`TOP` (the
  largest), the scale the full-size drawing stands for (the largest keeps the style's size, the
  smallest draws at ``BOTTOM / TOP`` of it; a shape in :data:`BOTTOMS` has a narrower ladder of
  its own, so its smallest size still fills the figure area, #1049 #1214; a family of shapes can
  keep its rows in its own module of :mod:`size_ladder_families`, #1202). A product with one
  size has no ladder and is not scaled (:func:`size_scale` is ``None``).
- THE PRIMARY SIZE is the one dimension that is bigger or smaller (:func:`primary`): the first key
  of the type's declared axis (:data:`size_axes.AXES`) that varies within the product. That is a
  footwear chart row (its UK, EU and US sizes are one rung), a letter size, a kids' age size, a
  garment number or a measure, and for a two-dimensional size its first dimension only (a bra's
  band, a trouser's waist). A fit that is not bigger or smaller (petite, regular, tall, a bra's
  cup, a jean's inside leg) is not read, so it shares its rung's image.
- WHAT IS NOT SCALED is what no type declares (:data:`size_axes.NOT_SIZES`): a fit, a rating, a
  count, and a pack, which keeps :mod:`pack_scale`.
- ANCHORING. The drawing is scaled about its own bottom center (:func:`stand`), so a ladder reads
  as items standing on one floor. The largest rung is the drawing as it was (``TOP`` is the
  scale the full-size drawing stands for, not a measured share of the sheet), and a smaller
  rung is that drawing times ``scale / TOP``.
"""

from __future__ import annotations

import re
from typing import Any

from synthetic_ecommerce_data.core.size_rungs import BOTTOM, TOP, scale_at
from synthetic_ecommerce_data.domains.retail import (
    linen_looks,
    size_axes,
    size_ladder_families,
    textured_looks,
)

__all__ = [
    "BOTTOM",
    "BOTTOMS",
    "TOP",
    "bottom",
    "primary",
    "scale_at",
    "size_scale",
    "spec",
    "stand",
]

#: A drawing shape's own smallest rung, narrower than the shared :data:`BOTTOM` (#1049). A bicycle
#: fills the figure area at full size, and its smallest frame draws at 0.74 / 0.90 = 0.82 of that
#: (the shared ladder: 0.61), so every frame size still spans most of the figure area. A dining
#: table's, a bookcase's, a mirror's and a sofa bed's smallest size draws at 0.84 / 0.90 = 0.93 of
#: its largest, so it too holds half of the product area (#1214), and so does a plant pot's
#: smallest diameter (#1212); a desk fan's smallest blade size and a ceiling fan's smallest span
#: draw at 0.86 / 0.90 = 0.96 of its largest (#1211), and so do a kettle's and an air fryer's
#: smallest capacity (#1211, slice 2), a balance bike's or a trike's smallest wheel (#1209), and a
#: monitor's or a TV's smallest screen, a cable's shortest length and a laptop sleeve's smallest
#: size (#1210, slice 3), and a saucepan's, a frying pan's, a casserole's, a kitchen bin's and a
#: storage box's smallest size, a kitchen knife's shortest blade, and a chopping board's and a
#: brownie tin's smallest size, and a tumbler's and a travel cup's smallest capacity (#1208), and a
#: hairbrush's smallest head (#1207), and a microwave's smallest capacity, a house plant's
#: smallest pot, a bouquet's fewest stems, and a crossbody, shoulder, messenger or laptop bag's
#: smallest size, and a knitting needle's and a crochet hook's smallest size in millimeters
#: (#1372), and the smallest size of leggings, joggers, shorts, cycling shorts, a tracksuit, a
#: skirt, men's pants, trousers, a dress and a shirt dress (#1189), and of a costume and a
#: tablecloth (#1450), of the swimwear (#1200), and a potted tree's smallest height (#1559), and
#: the smallest size of kids' underwear, snow trousers, a romper, a leotard, overalls, baby
#: trousers and a girl's skirt (#1450), and a clock's, an artificial bunch's and a decorative
#: tray's smallest size (#1205), and a garden hose's shortest length, a potted herb's smallest pot,
#: a lawn mower's and a grass trimmer's smallest cut and a barbecue's smallest grill (#1201). and
#: the smallest age of a school garment (#1204).
BOTTOMS: dict[str, float] = {
    **size_ladder_families.bottoms(),
    "cycling_shorts": 0.86, "joggers": 0.86, "leggings": 0.86, "mens_pants": 0.86, "shorts": 0.86,
    "skirt": 0.86, "tracksuit": 0.86, "trousers": 0.86, "dress": 0.86, "shirt_dress": 0.86,
    "costume": 0.86,
    # The smallest size of each kit_outdoor_winter shape, drawn textured by #1202 (slice 2).
    "bike_light": 0.86, "bike_lock": 0.86, "bottle_insul": 0.86, "cooler": 0.86,
    "hiking_backpack": 0.86, "ski_goggles": 0.86, "sled": 0.86, "snowboard": 0.86,
    "swimsuit": 0.88, "bikini_top": 0.88, "bikini_bottoms": 0.88, "swim_bottoms": 0.88,
    "tankini": 0.88, "swim_shorts": 0.88, "kids_swimsuit": 0.88, "cover_up": 0.88,
    "changing_robe": 0.88,
    "kids_underwear": 0.86, "snow_trousers": 0.86, "romper": 0.86, "leotard": 0.86,
    "overalls": 0.86, "baby_trousers": 0.86, "girls_skirt": 0.86,
    "knitting_needles": 0.86, "crochet_hook": 0.86,
    "air_fryer": 0.86, "bicycle": 0.74, "bookcase": 0.84, "cable": 0.86, "ceiling_fan": 0.86,
    "desk_fan": 0.86, "dining_table": 0.84, "kettle": 0.86, "laptop_sleeve": 0.86, "mirror": 0.84,
    "monitor": 0.86, "plant_pot": 0.84, "ride_on": 0.86, "sofa_bed": 0.84, "tv": 0.86,
    "saucepan": 0.86, "frying_pan": 0.86, "casserole": 0.86, "kitchen_bin": 0.86,
    "storage_box": 0.86, "hairbrush": 0.86, "kitchen_knife": 0.86, "chopping_board": 0.86,
    "brownie_tin": 0.86, "tumbler": 0.86, "travel_cup": 0.86, "microwave": 0.86,
    "house_plant": 0.86, "cut_flowers": 0.86, "crossbody_bag": 0.86, "shoulder_bag": 0.86,
    "messenger_bag": 0.86, "laptop_bag": 0.86, "tablecloth": 0.86, "potted_tree": 0.86,
    "garden_hose": 0.86, "potted_herb": 0.86, "lawn_mower": 0.86, "grass_trimmer": 0.86,
    "bbq": 0.86,
    "clock": 0.86, "stems": 0.86, "trinket_tray": 0.86,
    "kickboard": 0.86, "picnic_blanket": 0.86, "yoga_mat": 0.9,
    "pe_shorts": 0.88, "school_blazer": 0.88, "school_pinafore": 0.88, "school_polo": 0.88,
    "school_shirt": 0.88, "school_skirt": 0.88, "school_socks": 0.88, "school_trousers": 0.88,
}  # fmt: skip


def bottom(rec: dict) -> float:
    """The scale the smallest rung of ``rec``'s ladder stands for (a shape's own, or BOTTOM)."""
    own = linen_looks.bottom(rec) or textured_looks.BOTTOMS.get(textured_looks.look(rec) or "")
    return own or BOTTOMS.get(rec.get("drawing", {}).get("shape", ""), BOTTOM)


#: Letter sizes, smallest first; "2XL" is the same rung as "XXL".
LETTERS = ("XXXS", "XXS", "XS", "S", "M", "L", "XL", "XXL", "XXXL", "XXXXL")
_ALIASES = {"2XS": "XXS", "3XS": "XXXS", "2XL": "XXL", "3XL": "XXXL", "4XL": "XXXXL"}
#: A size sold by a word, on its own ladder; only the words of one product are ever compared.
#: The UK shoe size bands a school sock is sold in, a child's to a teenager's: a child's sizes run
#: up to 13 and start again at 1, so no band's opening number is its place.
SOCK_BANDS = ("UK 6-8.5", "UK 9-12", "UK 12.5-3.5", "UK 4-7")
WORDS = {
    **{word: float(rank) for rank, word in enumerate(("Small", "Medium", "Large"))},
    **{word: float(rank) for rank, word in enumerate(SOCK_BANDS)},
    **{
        word: float(rank)
        for rank, word in enumerate(
            ("Single", "Small Double", "Double", "King Size", "Super King Size")
        )
    },  # fmt: skip
    **{word: float(rank) for rank, word in enumerate(("Hand Towel", "Bath Towel", "Bath Sheet"))},
}
_LEADING = re.compile(r"\d+(?:\.\d+)?")
#: A baby's or child's age size, in months or years: "0-3 Mths", "2-3 Yrs", "6 Yrs".
_AGE = re.compile(r"(\d+(?:\.\d+)?)(?:-\d+(?:\.\d+)?)?\s*(Mths?|Yrs?)$", re.IGNORECASE)
#: Two dimensions, which rank by their area: "140 x 200 cm", "5 x 7 in".
_AREA = re.compile(r"(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)")
#: A height in meters, beside the same plant's in centimeters: "1.2 m".
_METERS = re.compile(r"(\d+(?:\.\d+)?)\s*m$")


def _letter(text: str) -> int | None:
    word = text.strip().upper()
    word = _ALIASES.get(word, word)
    return LETTERS.index(word) if word in LETTERS else None


def _value_order(text: str) -> float:
    """A size's place on its ladder: a word's or a letter's index, else what it measures (a
    bed's "King Size (5 ft)", an age "3-4 Yrs" or "0-3 Mths", a rug's "120 x 170 cm"), else the
    number it opens with (a waist "28", a bra "32B" is band 32)."""
    word = WORDS.get(text.split(" (")[0].strip())
    if word is not None:
        return word
    letter = _letter(text.split("/")[0])  # a pair ("S/M": socks, tights) ranks by its first size
    if letter is not None:
        return float(letter)
    if text.strip().lower() == "newborn":
        return -1.0
    age = _AGE.match(text.strip())
    if age is not None:  # months and years on one scale, as a baby's range runs into a child's
        return float(age.group(1)) * (12 if age.group(2).lower().startswith("y") else 1)
    area = _AREA.match(text.strip())
    if area is not None:
        return float(area.group(1)) * float(area.group(2))
    meters = _METERS.match(text.strip())
    if meters is not None:
        return float(meters.group(1)) * 100
    found = _LEADING.match(text.strip())
    if found is None:
        raise ValueError(f"size {text!r} has no place on a size ladder")
    return float(found.group())


def primary(rec: dict, sku: dict) -> tuple[str, str] | None:
    """``(key, value)``: the SKU's primary size, or ``None`` when its sizes do not scale: the
    first key of its type's axis that varies within the product and that the SKU carries."""
    for key in size_axes.AXES.get(rec["product_type"], ()):
        if key in sku and len({str(s[key]) for s in rec["skus"] if key in s}) > 1:
            return key, str(sku[key])
    return None


def _order(rec: dict, key: str, value: str) -> float:
    """Where a primary size sits on the ladder: its footwear chart row, else its value's order.
    Sizes with one order (a bra's cups of one band) are one rung."""
    if "Footwear" in rec["department"]:  # the chart's row order: "10 Infant" is not a number
        chart = [str(v) for v in rec.get("size_options", {}).get(key, ())]
        if value not in chart:
            raise ValueError(f"{rec['product_id']}: size {value!r} is on no row of its chart")
        return float(chart.index(value))
    return _value_order(value)


def size_scale(rec: dict, sku: dict) -> float | None:
    """The scale the SKU's drawing stands for on its ladder, or ``None`` when it is not scaled."""
    own = primary(rec, sku)
    if own is None:
        return None
    key, value = own
    # each distinct size placed once, not once per SKU: a 100-SKU style asked 100 times (#790)
    ladder = sorted({_order(rec, key, v) for v in {str(s[key]) for s in rec["skus"] if key in s}})
    if len(ladder) < 2:
        return None
    return scale_at(ladder.index(_order(rec, key, value)), len(ladder), bottom(rec))


def stand(body: str, defs: str, size_scale: float | None) -> str:
    """``body`` scaled to ``size_scale`` about its own bottom center.

    The largest rung (and a drawing with no ladder) comes back as it is. ``defs`` holds what the
    body refers to (a pattern, a clip), so the body can be measured.
    """
    if size_scale is None or size_scale >= TOP:
        return body
    from synthetic_ecommerce_data.domains.retail import (
        sheet_extent,  # noqa: PLC0415 -- the measure is needed only for a scaled rung
    )

    svg = f'<svg xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body}</svg>'
    box = sheet_extent.reach(svg)
    if box is None:
        return body
    x, y = (box[0] + box[2]) / 2, box[3]
    ratio = size_scale / TOP
    return (
        f'<g class="size" transform="translate({x:g} {y:g}) scale({ratio:.4f}) '
        f'translate({-x:g} {-y:g})">{body}</g>'
    )


def spec(rec: dict, sku: dict) -> dict[str, Any]:
    """What a scaled SKU adds to its drawing spec (so to its image id); nothing when unscaled."""
    scale = size_scale(rec, sku)
    return {} if scale is None else {"size_scale": scale}
