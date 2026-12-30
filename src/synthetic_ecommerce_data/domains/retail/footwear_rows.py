"""Footwear of gen#125 (prototype): thirty-one styles across women's, men's and kids'.

One :class:`FootwearStyle` is one product page and one document (the gen#125
ruling): its SKUs are color x width x size, nested. A size is held in one
field per size system, ``size_uk``, ``size_eu`` and ``size_us``, all three
read from ONE chart row of the style's audience (:data:`CHARTS`, core's
:mod:`~synthetic_ecommerce_data.core.size_charts`), so they can never
disagree. Slippers add a letter ``size`` (S, M, L) whose row gives each
system's range ("5-6"); the scaled build sells them in single UK sizes instead
(:mod:`shoe_grid`, gen#935). ``width`` is a selector too: Standard, Wide and
Extra Wide for adults, the F, G and H fittings for kids' school shoes; a
non-standard width is cut only in the sizes ``wide`` names.

Half sizes are cut only where a shoe really comes in them (trainers, running
shoes, brogues, loafers), never in wellies, slippers or kids' sizes. Each
color names its upper material, so the drawing (:mod:`kit_footwear`, shape
``shoe``) and the ``upper_material`` facet agree. The safety boot is the
workwear bridge: department Footwear and Workwear & PPE, rated S3.

:data:`BOOTS` is a distractor row of the "Complements and accessories" class
(:mod:`distractors`): a car boot organiser, boot polish and welly boot socks
say *boot* more often than a boot does. :func:`catalog` is the text corpus it
is checked over. Every brand, line and style name is invented.
"""

# ruff: noqa: E501 -- one style per block reads better than wrapped data (prototype only).

from __future__ import annotations

import copy
import functools
from dataclasses import dataclass
from typing import Any

from synthetic_ecommerce_data.core import size_charts
from synthetic_ecommerce_data.domains.retail import dark_blues
from synthetic_ecommerce_data.domains.retail import distractors as dz
from synthetic_ecommerce_data.domains.retail.breadth_rows import Row
from synthetic_ecommerce_data.domains.retail.class_model import BRAND_OWNER, COLOR_FAMILIES, _digest
from synthetic_ecommerce_data.domains.retail.colorwords import plain
from synthetic_ecommerce_data.domains.retail.departments import check as check_departments
from synthetic_ecommerce_data.domains.retail.promotion import values as promotion_values
from synthetic_ecommerce_data.domains.retail.real_classes import badges
from synthetic_ecommerce_data.domains.retail.type_registry import Home, TypeSpec
from synthetic_ecommerce_data.domains.retail.variants import (
    Color,
    attr,
    cw,
    drawing,
    product,
    swatch,
)

# ==========================================================================
# Size charts: one row per size, (UK, EU, US), read from core (:mod:`.size_charts`)
# ==========================================================================

Row3 = size_charts.Row

#: Women's: UK 5 = EU 38 = US 7.
WOMEN = size_charts.WOMENS_SHOES
#: Men's: UK 9 = EU 43 = US 10.
MEN = size_charts.MENS_SHOES
#: Kids': infant sizes to 13, then junior sizes from 1; whole sizes only.
KIDS = size_charts.KIDS_SHOES
#: Slippers come in letter sizes, each spanning two shoe sizes per system.
SLIPPERS_WOMEN = size_charts.SLIPPERS_WOMEN
SLIPPERS_MEN = size_charts.SLIPPERS_MEN
CHARTS: dict[str, dict[str, Row3]] = {
    "women": WOMEN, "men": MEN, "kids": KIDS,
    "slippers_women": SLIPPERS_WOMEN, "slippers_men": SLIPPERS_MEN,
}  # fmt: skip


def run(lo: str, hi: str, halves_to: float | None = None, chart: str = "women") -> tuple:
    """The chart's sizes ``lo`` to ``hi`` in order, half sizes only up to ``halves_to``."""
    keys = list(CHARTS[chart])
    out = keys[keys.index(lo) : keys.index(hi) + 1]
    return tuple(
        s for s in out
        if not s.endswith(".5") or (halves_to is not None and float(s) <= halves_to)
    )  # fmt: skip


def chart_of(doc: dict) -> str:
    """The :data:`CHARTS` key a footwear doc's sizes are read from."""
    root = {v: k for k, v in ROOTS.items()}[doc["category_path"][0]]
    return f"slippers_{root}" if "size" in doc["size_options"] else root


# ==========================================================================
# Vocabularies and kinds
# ==========================================================================

MATERIALS = ("leather", "suede", "nubuck", "patent", "canvas", "synthetic", "mesh",
             "rubber", "jute")  # fmt: skip
CLOSURES = ("Lace-Up", "Slip-On", "Zip", "Buckle", "Elastic Gusset", "Hook & Loop",
            "Pull-On", "Ankle Strap", "Slingback")  # fmt: skip
#: kind -> (product type, category nodes under the audience root, heel height
#: in mm, the :mod:`kit_footwear` kind that draws it).
TYPES: dict[str, tuple[str, tuple[str, ...], int, str]] = {
    "trainer": ("Trainers", ("Shoes", "Trainers"), 30, "trainer"),
    "running": ("Running Shoes", ("Shoes", "Sports Shoes", "Running Shoes"), 32, "running"),
    "ankle_boot": ("Ankle Boots", ("Shoes", "Boots", "Ankle Boots"), 60, "ankle_boot"),
    "chelsea": ("Chelsea Boots", ("Shoes", "Boots", "Chelsea Boots"), 30, "chelsea"),
    "chukka": ("Chukka Boots", ("Shoes", "Boots", "Chukka Boots"), 25, "chukka"),
    "knee_boot": ("Knee High Boots", ("Shoes", "Boots", "Knee High Boots"), 45, "knee_boot"),
    "walking_boot": ("Walking Boots", ("Shoes", "Boots", "Walking Boots"), 35, "walking_boot"),
    "safety_boot": ("Safety Boots", ("Shoes", "Boots", "Safety Boots"), 35, "safety_boot"),
    "welly": ("Wellies", ("Shoes", "Wellies"), 25, "welly"),
    "sandal": ("Sandals", ("Shoes", "Sandals"), 15, "sandal"),
    "court": ("Court Shoes", ("Shoes", "Heels", "Court Shoes"), 95, "court"),
    "block_heel": ("Block Heels", ("Shoes", "Heels", "Block Heels"), 60, "block_heel"),
    "kitten": ("Kitten Heels", ("Shoes", "Heels", "Kitten Heels"), 35, "kitten"),
    "ballet": ("Ballet Pumps", ("Shoes", "Flats", "Ballet Pumps"), 5, "ballet"),
    "loafer": ("Loafers", ("Shoes", "Loafers"), 20, "loafer"),
    "brogue": ("Brogues", ("Shoes", "Brogues"), 25, "brogue"),
    "school": ("School Shoes", ("Shoes", "School Shoes"), 15, "brogue"),
    "slipper": ("Slippers", ("Shoes", "Slippers"), 15, "slipper"),
    # gen#216: each draws as its own kind (kit_footwear), its variant axes as drawing params
    "plimsoll": ("Plimsolls", ("Shoes", "Plimsolls"), 10, "plimsoll"),
    "clog": ("Clogs", ("Shoes", "Clogs"), 30, "clog"),
    "wedge": ("Wedges", ("Shoes", "Wedges"), 60, "wedge"),
    "espadrille": ("Espadrilles", ("Shoes", "Espadrilles"), 10, "espadrille"),
    # The product type is "Platform Trainers" but the category leaf is "Platform Shoes" on
    # purpose: beside "Trainers" the leaf fails the head-noun rule (test_retail_tree_nesting_283),
    # and nested under "Trainers" it would be a parent, which a leaf never is
    # (real_classes.check_category_paths). "Shoes" siblings School/Jelly/Barefoot Shoes fit.
    "platform_trainer": ("Platform Trainers", ("Shoes", "Platform Shoes"), 45, "platform_trainer"),
    "mule": ("Mules", ("Shoes", "Mules"), 5, "mule"),
    "jelly": ("Jelly Shoes", ("Shoes", "Jelly Shoes"), 10, "jelly"),
    "barefoot": ("Barefoot Shoes", ("Shoes", "Barefoot Shoes"), 0, "barefoot"),
}

#: The kinds a retailer files under ``Formal Shoes`` (gen#606): "dress shoes" and "smart shoes"
#: mean these, and no node grouped them. A kind is placed under the node by its gender
#: (:func:`nodes_of`), not in :data:`TYPES`. The court shoes join the women's node as a second
#: path of their own (:mod:`multi_path`) and stay under ``Heels``.
FORMAL_NODE = "Formal Shoes"
FORMAL_KINDS = frozenset({"brogue", "loafer"})
FORMAL_GENDERS = frozenset({"men", "women"})


def nodes_of(kind: str, gender: str) -> tuple[str, ...]:
    """The category nodes under the audience root of a shoe ``kind`` sold to ``gender``."""
    nodes = TYPES[kind][1]
    if kind in FORMAL_KINDS and gender in FORMAL_GENDERS:
        return (nodes[0], FORMAL_NODE, *nodes[1:])
    return nodes


#: (color, color family, upper material).
Shade = tuple[Color, str, str]


def sh(name: str, hex_: str, family: str, material: str, pattern: str = "solid",
       accent: str = "#333333") -> Shade:  # fmt: skip
    return (cw(name, hex_, pattern, accent), family, material)


# ==========================================================================
# The style
# ==========================================================================


def axes_from(kind: str, e: dict[str, Any], heel: Any) -> dict[str, str]:
    """The drawing params of a shoe kind's variant axes (:data:`kit_footwear.AXES`), from the
    values of the attributes ``e`` (key -> value) and the heel height in millimetres.

    The one place an attribute's wording becomes the kit's word ("Back strap" is ``back``): a
    style's drawing is built with it and :func:`fit_axes` redraws a derived style with it."""
    if kind == "wedge":
        return {"heel": str(heel)}
    if kind == "espadrille":
        return {"heel": e["heel_type"].lower()}
    if kind == "mule":
        return {"heel": e["heel_type"].lower(), "toe": e["toe_style"].lower()}
    if kind == "platform_trainer":
        return {"platform": str(e["platform_height"])}
    if kind == "clog":
        return {"strap": "back" if e["strap"] == "Back strap" else "none", "body": e["material"].lower()}
    if kind == "jelly":
        return {"style": e["jelly_style"].lower(), "glitter": e["glitter"].lower()}
    if kind == "barefoot":
        return {"sole": str(e["sole_thickness"])}
    return {}


def fit_axes(rec: dict) -> None:
    """Redraw a derived shoe's variant axes from the attributes it ended up with (gen#512).

    :func:`scale.derive` swaps a changed attribute value into the drawing's params as the
    attribute spells it, which is the kit's word only when the two are spelled alike: a clog
    derived to "Back strap" drew ``strap='back strap'``, which the kit refuses, and one derived
    to "None" kept ``strap='back'``.
    """
    drawing_ = rec["drawing"]
    params = drawing_.get("params") or {}
    if drawing_.get("shape") != "shoe" or "kind" not in params:
        return
    e = {a["key"]: a["value"] for a in rec["attributes"]}
    params |= axes_from(params["kind"], e, e.get("heel_height"))


@dataclass(frozen=True)
class FootwearStyle:
    code: str
    title: str
    brand: str
    #: women | men | kids: the category root and the size chart.
    gender: str
    kind: str  # a key of TYPES
    price: float
    description: str
    colors: tuple[Shade, ...]
    sizes: tuple[str, ...]
    closure: str
    sole: str
    toe: str = "Round"
    widths: tuple[str, ...] = ("Standard",)
    #: The sizes every width after the first is cut in; () means every size.
    wide: tuple[str, ...] = ()
    #: Kids: the price of a junior size (infant sizes cost ``price``).
    junior_price: float | None = None
    heel_mm: int | None = None
    lining: str | None = None
    product_line: str | None = None
    was_price: float | None = None
    trending: bool = False
    online_only: bool = False
    #: Also sold as personal protective equipment (department Workwear & PPE).
    workwear: bool = False
    label: str | None = None
    #: More attributes: (key, name, value) or (key, name, value, unit code).
    extra: tuple[tuple, ...] = ()

    def __post_init__(self) -> None:
        if self.kind not in TYPES:
            raise ValueError(f"{self.code}: unknown kind {self.kind!r}")
        chart = self.chart
        bad = [s for s in self.sizes if s not in CHARTS[chart]]
        if bad:
            raise ValueError(f"{self.code}: size {bad} is not on the {chart} chart")
        if not set(self.wide) <= set(self.sizes):
            raise ValueError(f"{self.code}: a wide fit size the style is not cut in")
        if not 2 <= len(self.colors) <= 6:
            raise ValueError(f"{self.code}: {len(self.colors)} colors, not 2 to 6 colors")
        for c, family, material in self.colors:
            if material not in MATERIALS:
                raise ValueError(f"{self.code}: {c[0]} has material {material!r}")
            if family not in COLOR_FAMILIES:
                raise ValueError(f"{self.code}: {c[0]} has color family {family!r}")
        if self.closure not in CLOSURES:
            raise ValueError(f"{self.code}: unknown closure {self.closure!r}")
        if (self.junior_price is not None) != (self.gender == "kids"):
            raise ValueError(f"{self.code}: a junior price is for a kids style only")

    @property
    def chart(self) -> str:
        return f"slippers_{self.gender}" if self.kind == "slipper" else self.gender

    def _price(self, size: str) -> float:
        return self.junior_price if "Junior" in size and self.junior_price else self.price

    def axes(self, heel: int) -> dict[str, str]:
        """The drawing params of the kind's variant axes, read from the attributes the record
        states, so the picture and the attribute are one fact (:func:`axes_from`)."""
        return axes_from(self.kind, {k: v for k, _, v, *_ in self.extra}, heel)

    def skus(self) -> list[dict]:
        """Color x width x size; a later width only in :attr:`wide` (when named)."""
        chart = CHARTS[self.chart]
        out = []
        for color, _, material in self.colors:
            for width in self.widths:
                for s in self.sizes:
                    if width != self.widths[0] and self.wide and s not in self.wide:
                        continue
                    uk, eu, us = chart[s]
                    row = {"color": color[0], "upper_material": material.title()}
                    row |= {"size": s} if self.kind == "slipper" else {}
                    row |= {"size_uk": uk, "size_eu": eu, "size_us": us, "width": width,
                            "price": self._price(s),
                            # About one SKU in nine is sold out, differently per color.
                            "in_stock": _digest(self.code, color[0], width, s) % 9 != 0}  # fmt: skip
                    out.append(row)
        return out

    def doc(self) -> dict:
        """The style's one document, its SKUs nested (:func:`variants.product`)."""
        ptype, _, heel, draw = TYPES[self.kind]
        nodes = nodes_of(self.kind, self.gender)
        heel = heel if self.heel_mm is None else self.heel_mm
        h = _digest(self.code)
        skus = self.skus()
        prices = [s["price"] for s in skus]
        lead, _, lead_material = self.colors[0]
        materials = list(dict.fromkeys(m for _, _, m in self.colors))
        attrs = [
            attr("closure", "Closure", self.closure),
            # One entry per material, Title Case: a facet lists each as a value of its own
            # (gen#472), as the SKUs' own ``upper_material`` does.
            *(attr("upper_material", "Upper material", m.title()) for m in materials),
            attr("sole", "Sole", self.sole),
            attr("toe", "Toe", self.toe),
            # MMT is UN/CEFACT's millimetre.
            attr("heel_height", "Heel height", heel, "MMT"),
        ]
        if self.lining:
            attrs.append(attr("lining", "Lining", self.lining))
        attrs += [attr(k, n, v, *u) for k, n, v, *u in self.extra]
        dept = ["Footwear", *(["Workwear & PPE"] if self.workwear else [])]
        rec = {
            "title": self.title,
            "brand": self.brand,
            "brand_owner": BRAND_OWNER[self.brand],
            "department": check_departments(dept, self.title),
            "category_path": [ROOTS[self.gender], *nodes],
            "category_leaf": nodes[-1],
            "description": self.description,
            "attributes": attrs,
            "drawing": drawing("shoe", lead, self.label, kind=draw, material=lead_material,
                               closure=self.closure, **self.axes(heel)),  # fmt: skip
            "collections": [],
            "currency": "GBP",
            "product_type": ptype,
            "audience": "kids" if self.gender == "kids" else "adult",
            "sold_last_5_days": 3 + h % 240,
            "rating": round(3.6 + (h % 14) / 10, 1),
            "review_count": 5 + (h >> 8) % 1700,
            "price_min": min(prices),
            "price_max": max(prices),
            "online_only": self.online_only,
            "trending": self.trending,
        }
        if self.was_price is not None:
            rec["was_price"] = self.was_price
            rec["discount_pct"] = round(100 * (self.was_price - min(prices)) / self.was_price)
            rec["promotion"] = promotion_values(f"FTW-{self.code}")
        if self.product_line is not None:
            rec["product_line"] = self.product_line
        swatches = {c[0]: swatch(c, family) for c, family, _ in self.colors}
        return product(f"FTW-{self.code}", skus, swatches, **rec)


# ==========================================================================
# The styles
# ==========================================================================

STD_WIDE = ("Standard", "Wide")
W_RUN = run("3", "9", 8.5)
W_WHOLE = run("3", "8")
M_RUN = run("6", "13", 12, "men")
M_DRESS = run("6", "12", 11, "men")
INFANT_JUNIOR = run("4 Infant", "2 Junior", chart="kids")
#: The category root of each footwear gender (gen#304: Mens and Womens, as Kids).
ROOTS = {"women": "Womens", "men": "Mens", "kids": "Kids"}
_W, _M, _K = "women", "men", "kids"

WOMENS = (
    FootwearStyle("WTRCNV", "Canvas Lace-Up Trainers", "Larkmoor", _W, "trainer", 26.0,
                  "Low canvas trainers with a cushioned insole and a vulcanised rubber sole.",
                  (sh("White", "#f7f5ef", "white", "canvas"), sh("Navy", dark_blues.NAVY, "navy", "canvas"),
                   sh("Black", "#2a2a2e", "black", "canvas"), sh("Sage", "#9bae8f", "green", "canvas"),
                   sh("Orange", "#e8742a", "orange", "canvas")),
                  W_WHOLE, "Lace-Up", "Rubber"),
    FootwearStyle("WTRLTH", "Leather Chunky Trainers", "Larkmoor", _W, "trainer", 45.0,
                  "Smooth leather trainers on a deep, lightweight sole with a padded collar.",
                  (sh("White", "#fbfaf6", "white", "leather"), sh("Blush", "#e8b9b3", "pink", "leather"),
                   sh("Black", "#2a2a2e", "black", "leather")),
                  run("3", "8", 7.5), "Lace-Up", "Rubber", heel_mm=40, trending=True),
    FootwearStyle("WRUNCR", "Stridewell Speed Neutral Road Running Shoes", "Stridewell", _W, "running", 95.0,
                  "Neutral road running shoes with a soft foam midsole and a breathable mesh "
                  "upper. Reflective heel tab.",
                  (sh("Lilac Haze", "#b9a3d6", "pink", "mesh"), sh("Black Ice", "#24262b", "black", "mesh"),
                   sh("Coral Glow", "#f07d5e", "orange", "mesh"),
                   sh("Glacier Blue", "#8fc1e3", "blue", "mesh"), sh("Orange", "#e8742a", "orange", "mesh")),
                  W_RUN, "Lace-Up", "EVA foam", widths=STD_WIDE, wide=run("4", "8", 7.5),
                  product_line="Speed", extra=(("drop", "Heel drop", "8mm"),)),
    FootwearStyle("WANKBL", "Suede Block Heel Ankle Boots", "Calderby & Lune", _W, "ankle_boot",
                  79.0, "Soft suede ankle boots on a stacked block heel, with an inside zip.",
                  (sh("Black Suede", "#26262a", "black", "suede"),
                   sh("Tan Suede", "#b5835a", "brown", "suede"),
                   sh("Taupe Suede", "#8f8174", "grey", "suede")),
                  W_WHOLE, "Zip", "Rubber", toe="Almond", widths=STD_WIDE, wide=run("4", "8")),
    FootwearStyle("WCHLSA", "Leather Chelsea Boots", "Larkmoor", _W, "chelsea", 65.0,
                  "Pull-on leather Chelsea boots with elastic side panels and a cleated sole.",
                  (sh("Black Leather", "#232326", "black", "leather"),
                   sh("Brown Leather", "#6b4430", "brown", "leather"),
                   sh("Burgundy", "#6e1f2f", "red", "leather")),
                  run("3", "9"), "Elastic Gusset", "Rubber", widths=STD_WIDE, wide=run("4", "8")),
    FootwearStyle("WKNEBT", "Leather Knee High Boots", "Calderby & Lune", _W, "knee_boot", 129.0,
                  "Tall leather riding boots with a full-length inside zip and a low block heel.",
                  (sh("Black Leather", "#232326", "black", "leather"),
                   sh("Chestnut", "#8a4b2a", "brown", "leather")),
                  W_WHOLE, "Zip", "Rubber", toe="Almond", was_price=159.0,
                  extra=(("calf", "Calf circumference", "36cm"),)),
    FootwearStyle("WWLKFS", "Stridewell Summit Waterproof Walking Boots", "Stridewell", _W, "walking_boot",
                  89.0, "Nubuck hiking boots with a waterproof membrane and a deep lug sole.",
                  (sh("Slate", "#5d646b", "grey", "nubuck"), sh("Plum", "#6b3a5a", "pink", "nubuck"),
                   sh("Moss", "#5f6b3f", "green", "nubuck")),
                  W_RUN, "Lace-Up", "Rubber lug", lining="Waterproof membrane",
                  product_line="Summit", extra=(("waterproof", "Waterproof", "Yes"),)),
    # gen#1519: the women's safety boot, cut on the women's last; filed under Foot protection too.
    FootwearStyle("WSAFS3", "Composite Toe Cap Safety Boots S3", "Ferrowick Denim", _W, "safety_boot",
                  65.0, "Leather work boots cut on a women's last, with a composite toe cap and a "
                  "composite midsole, rated S3: water resistant, antistatic and slip resistant (SRC).",
                  (sh("Black", "#1f1f22", "black", "leather"), sh("Honey", "#b07a3a", "brown", "nubuck"),
                   sh("Grey", "#6e7176", "grey", "nubuck")),
                  run("3", "9"), "Lace-Up", "Rubber, SRC slip resistant", toe="Composite Toe Cap",
                  widths=STD_WIDE, wide=run("4", "8"), workwear=True, label="S3",
                  extra=(("safety_rating", "Safety rating", "S3"),
                         ("safety_standard", "Safety standard", "EN ISO 20345"),
                         ("toe_cap", "Toe cap", "Composite"),
                         ("midsole", "Midsole", "Composite, penetration resistant"))),
    FootwearStyle("WSNDTS", "Leather Two-Strap Sandals", "Wrenfield", _W, "sandal", 32.0,
                  "Flat leather sandals with two buckled straps and a cushioned footbed.",
                  (sh("Tan", "#b07a45", "brown", "leather"), sh("Black", "#2a2a2e", "black", "leather"),
                   sh("Gold", "#cfae63", "gold", "leather"), sh("White", "#f7f5ef", "white", "leather")),
                  W_WHOLE, "Buckle", "Rubber"),
    FootwearStyle("WSNDSL", "Padded Footbed Sliders", "Wrenfield", _W, "sandal", 22.0,
                  "Easy slip-on sliders with a wide padded strap and a contoured footbed.",
                  (sh("Black", "#2a2a2e", "black", "synthetic"), sh("Cream", "#efe6d2", "cream", "synthetic"),
                   sh("Khaki", "#8a8456", "green", "synthetic")),
                  W_WHOLE, "Slip-On", "EVA foam", heel_mm=20),
    FootwearStyle("WCRTST", "Pointed Stiletto Court Shoes", "Larkmoor", _W, "court", 45.0,
                  "Classic pointed courts on a slim stiletto heel, with a padded insole.",
                  (sh("Black Patent", "#141416", "black", "patent"),
                   sh("Nude Patent", "#d8b49a", "cream", "patent"),
                   sh("Red Suede", "#b3202e", "red", "suede")),
                  run("3", "8", 7.5), "Slip-On", "Leather", toe="Pointed", widths=STD_WIDE,
                  wide=run("4", "8")),
    FootwearStyle("WBLKAS", "Block Heel Ankle Strap Shoes", "Wrenfield", _W, "block_heel", 39.0,
                  "Almond-toe shoes on a steady block heel with a buckled ankle strap.",
                  (sh("Black Suede", "#26262a", "black", "suede"),
                   sh("Tan Leather", "#a8703f", "brown", "leather"),
                   sh("Leopard", "#c9a26b", "multi", "suede", "leopard", "#3a2a1c")),
                  W_WHOLE, "Ankle Strap", "Rubber", toe="Almond", trending=True),
    FootwearStyle("WKITSB", "Kitten Heel Slingback Shoes", "Larkmoor", _W, "kitten", 42.0,
                  "Pointed slingbacks on a low kitten heel, with an elasticated back strap.",
                  (sh("Black Leather", "#232326", "black", "leather"),
                   sh("Cream Leather", "#efe4cf", "cream", "leather"),
                   sh("Silver", "#c7c9cc", "silver", "leather")),
                  W_WHOLE, "Slingback", "Leather", toe="Pointed"),
    FootwearStyle("WBALLT", "Leather Ballet Pumps", "Wrenfield", _W, "ballet", 29.0,
                  "Soft leather ballet flats with a bow trim and a flexible sole. Folds flat.",
                  (sh("Black", "#2a2a2e", "black", "leather"), sh("Navy", dark_blues.NAVY, "navy", "leather"),
                   sh("Nude", "#d9b8a0", "cream", "leather"),
                   sh("Leopard", "#c9a26b", "multi", "suede", "leopard", "#3a2a1c"),
                   sh("Red Patent", "#b3202e", "red", "patent")),
                  run("3", "9"), "Slip-On", "Leather", widths=("Standard", "Wide", "Extra Wide"),
                  wide=run("4", "8")),
    FootwearStyle("WLOAFP", "Leather Penny Loafers", "Larkmoor", _W, "loafer", 49.0,
                  "Polished leather loafers with a saddle strap and a low stacked heel.",
                  (sh("Black", "#2a2a2e", "black", "leather"), sh("Burgundy", "#6e1f2f", "red", "leather"),
                   sh("Tan", "#b07a45", "brown", "leather")),
                  run("3", "8", 7.5), "Slip-On", "Rubber"),
    FootwearStyle("WSLMOC", "Faux Fur Lined Moccasin Slippers", "Hollinwray Knits", _W, "slipper",
                  22.0, "Suede moccasin slippers lined in soft faux fur, on a grippy sole.",
                  (sh("Grey", "#9a9a9e", "grey", "suede"), sh("Dusky Pink", "#d7a1a6", "pink", "suede"),
                   sh("Navy", dark_blues.NAVY, "navy", "suede")),
                  tuple(SLIPPERS_WOMEN), "Slip-On", "Rubber", lining="Faux fur"),
    FootwearStyle("WWELGL", "Gloss Tall Wellies", "Thistle & Wren", _W, "welly", 35.0,
                  "Glossy rubber wellingtons with a side buckle and a ribbed, grippy sole.",
                  (sh("Navy", dark_blues.NAVY, "navy", "rubber"), sh("Olive", "#5f6b3a", "green", "rubber"),
                   sh("Red", "#b3202e", "red", "rubber")),
                  W_WHOLE, "Pull-On", "Rubber", extra=(("waterproof", "Waterproof", "Yes"),)),
)  # fmt: skip

MENS = (
    FootwearStyle("MTRLOW", "Leather Low Top Trainers", "Harbour & Pine", _M, "trainer", 45.0,
                  "Clean leather trainers with a padded collar and a stitched cupsole.",
                  (sh("White", "#fbfaf6", "white", "leather"), sh("Black", "#2a2a2e", "black", "leather"),
                   sh("White Navy", dark_blues.NAVY, "navy", "leather")),
                  run("6", "13", 11, "men"), "Lace-Up", "Rubber"),
    FootwearStyle("MRUNCR", "Stridewell Speed Neutral Road Running Shoes", "Stridewell", _M, "running", 95.0,
                  "Neutral road running shoes with a soft foam midsole and a breathable mesh "
                  "upper. Reflective heel tab.",
                  (sh("Black Ice", "#24262b", "black", "mesh"), sh("Citrus Lime", "#b7cf3a", "green", "mesh"),
                   sh("Storm Grey", "#70757c", "grey", "mesh"), sh("Cobalt", "#2b56b5", "blue", "mesh"),
                   sh("Orange", "#e8742a", "orange", "mesh")),
                  M_RUN, "Lace-Up", "EVA foam", widths=STD_WIDE, wide=run("7", "12", 11.5, "men"),
                  product_line="Speed", extra=(("drop", "Heel drop", "8mm"),)),
    FootwearStyle("MCHLSD", "Suede Chelsea Boots", "Harbour & Pine", _M, "chelsea", 69.0,
                  "Suede Chelsea boots with elastic side panels, a pull tab and a crepe-look sole.",
                  (sh("Tan Suede", "#b5835a", "brown", "suede"), sh("Navy Suede", dark_blues.NAVY_LIGHT, "navy", "suede"),
                   sh("Black Suede", "#26262a", "black", "suede")),
                  M_DRESS, "Elastic Gusset", "Rubber"),
    FootwearStyle("MCHKSD", "Suede Chukka Boots", "Harbour & Pine", _M, "chukka", 59.0,
                  "Two-eyelet suede desert boots on a light rubber sole.",
                  (sh("Sand Suede", "#c9b28c", "cream", "suede"), sh("Olive Suede", "#6b6b3a", "green", "suede"),
                   sh("Navy Suede", dark_blues.NAVY_LIGHT, "navy", "suede")),
                  run("6", "12", chart="men"), "Lace-Up", "Rubber"),
    FootwearStyle("MWLKFS", "Stridewell Summit Waterproof Walking Boots", "Stridewell", _M, "walking_boot",
                  99.0, "Nubuck hiking boots with a waterproof membrane and a deep lug sole.",
                  (sh("Brown", "#6b4a33", "brown", "nubuck"), sh("Charcoal", "#3f4247", "grey", "nubuck"),
                   sh("Moss", "#5f6b3f", "green", "nubuck")),
                  M_RUN, "Lace-Up", "Rubber lug", widths=STD_WIDE, wide=run("7", "12", chart="men"),
                  lining="Waterproof membrane", product_line="Summit",
                  extra=(("waterproof", "Waterproof", "Yes"),)),
    FootwearStyle("MBRODB", "Leather Derby Brogues", "Calderby & Lune", _M, "brogue", 85.0,
                  "Wingtip derby brogues in burnished leather, Goodyear welted on a leather sole.",
                  (sh("Tan", "#a8703f", "brown", "leather"), sh("Dark Brown", "#4a2f22", "brown", "leather"),
                   sh("Black", "#1f1f22", "black", "leather"), sh("Oxblood", "#5a1a22", "red", "leather")),
                  run("6", "12", 10.5, "men"), "Lace-Up", "Leather", widths=STD_WIDE,
                  wide=run("7", "11", chart="men"), extra=(("style", "Style", "Wingtip"),)),
    FootwearStyle("MLOAFP", "Leather Penny Loafers", "Harbour & Pine", _M, "loafer", 59.0,
                  "Hand-finished leather loafers with a saddle strap and a stacked heel.",
                  (sh("Black", "#1f1f22", "black", "leather"), sh("Brown", "#5c3a26", "brown", "leather"),
                   sh("Oxblood", "#5a1a22", "red", "leather")),
                  M_DRESS, "Slip-On", "Leather"),
    FootwearStyle("MSLMUL", "Sheepskin Lined Slippers", "Hollinwray Knits", _M, "slipper", 35.0,
                  "Suede slippers lined in warm sheepskin, with a hard-wearing sole.",
                  (sh("Chestnut", "#8a4b2a", "brown", "suede"), sh("Grey", "#7d7f84", "grey", "suede")),
                  tuple(SLIPPERS_MEN), "Slip-On", "Rubber", lining="Sheepskin"),
    FootwearStyle("MSAFS3", "Steel Toe Cap Safety Boots S3", "Ferrowick Denim", _M, "safety_boot",
                  59.0, "Leather work boots with a steel toe cap and steel midsole, rated S3: "
                  "water resistant, antistatic and slip resistant (SRC).",
                  (sh("Black", "#1f1f22", "black", "leather"), sh("Honey", "#b07a3a", "brown", "nubuck")),
                  run("6", "13", chart="men"), "Lace-Up", "Rubber, SRC slip resistant",
                  toe="Steel Toe Cap", workwear=True, label="S3",
                  extra=(("safety_rating", "Safety rating", "S3"),
                         ("safety_standard", "Safety standard", "EN ISO 20345"),
                         ("toe_cap", "Toe cap", "Steel"),
                         ("midsole", "Midsole", "Steel, penetration resistant"))),
    FootwearStyle("MWELNP", "Neoprene Lined Wellies", "Thistle & Wren", _M, "welly", 49.0,
                  "Rubber wellingtons lined in neoprene for warmth, with a padded heel kick.",
                  (sh("Green", "#3f5a3a", "green", "rubber"), sh("Black", "#1f1f22", "black", "rubber")),
                  run("6", "12", chart="men"), "Pull-On", "Rubber", lining="Neoprene",
                  extra=(("waterproof", "Waterproof", "Yes"),)),
)  # fmt: skip

KIDS_STYLES = (
    FootwearStyle("KTRHLT", "Kids' Hook & Loop Trainers", "Little Fernby", _K, "trainer", 18.0,
                  "Easy-on trainers with two hook and loop straps and a bendy rubber sole.",
                  (sh("Navy", dark_blues.NAVY, "navy", "synthetic"), sh("Pink", "#e88aa8", "pink", "synthetic"),
                   sh("Black", "#2a2a2e", "black", "synthetic"), sh("White", "#fbfaf6", "white", "synthetic"),
                   sh("Orange", "#e8742a", "orange", "synthetic")),
                  INFANT_JUNIOR, "Hook & Loop", "Rubber", junior_price=22.0),
    FootwearStyle("KRUNCR", "Kids' Stridewell Speed Road Running Shoes", "Stridewell", _K, "running", 45.0,
                  "Lightweight running shoes for kids with a foam midsole and a mesh upper.",
                  (sh("Cobalt", "#2b56b5", "blue", "mesh"), sh("Black Ice", "#24262b", "black", "mesh"),
                   sh("Lilac Haze", "#b9a3d6", "pink", "mesh"),
                   sh("Orange", "#e8742a", "orange", "mesh")),
                  run("10 Infant", "6 Junior", chart="kids"), "Lace-Up", "EVA foam",
                  junior_price=50.0, product_line="Speed"),
    FootwearStyle("KSCHLL", "Kids' Leather School Shoes", "Little Fernby", _K, "school", 32.0,
                  "Scuff-resistant leather school shoes with a hook and loop strap, in three "
                  "fittings.",
                  (sh("Black Leather", "#1f1f22", "black", "leather"),
                   sh("Black Patent", "#141416", "black", "patent")),
                  run("7 Infant", "5 Junior", chart="kids"), "Hook & Loop", "Rubber",
                  widths=("F", "G", "H"), junior_price=36.0),
    FootwearStyle("KWELPD", "Kids' Polka Dot Wellies", "Little Fernby", _K, "welly", 14.0,
                  "Bright rubber wellies with easy pull-on handles and a grippy sole.",
                  (sh("Red Polka Dot", "#c8102e", "red", "rubber", "polka", "#ffffff"),
                   sh("Navy Polka Dot", dark_blues.NAVY, "navy", "rubber", "polka", "#ffffff"),
                   sh("Pink Polka Dot", "#e88aa8", "pink", "rubber", "polka", "#ffffff")),
                  INFANT_JUNIOR, "Pull-On", "Rubber", junior_price=16.0,
                  extra=(("waterproof", "Waterproof", "Yes"),)),
    FootwearStyle("KSNDHL", "Kids' Hook & Loop Sandals", "Little Fernby", _K, "sandal", 16.0,
                  "Open sandals with a padded footbed and hook and loop straps.",
                  (sh("Navy", dark_blues.NAVY, "navy", "synthetic"), sh("Pink", "#e88aa8", "pink", "synthetic"),
                   sh("Silver", "#c7c9cc", "silver", "synthetic")),
                  INFANT_JUNIOR, "Hook & Loop", "Rubber", junior_price=18.0),
)  # fmt: skip

# gen#216: plimsolls, clogs, wedges, espadrilles, platform trainers, mules, jelly and barefoot
# shoes. Each type is three styles from three brands; the attributes the issue lists are `extra`
# entries, and the drawing's variant-axis params are read from them (`FootwearStyle.axes`).
W_ALL = run("3", "8")
M_ALL = run("6", "12", chart="men")
KIDS_RUN = run("10 Infant", "6 Junior", chart="kids")
_BLK, _WHT = ("Black", "#2a2a2e", "black"), ("White", "#f7f5ef", "white")
_RED, _YEL = ("Red", "#b3202e", "red"), ("Yellow", "#e8c43a", "yellow")
_GRN, _BLU = ("Green", "#3f7a4a", "green"), ("Blue", "#2b56b5", "blue")
_NAV = ("Navy", dark_blues.NAVY, "navy")


def _in(material: str, *colors: tuple[str, str, str]) -> tuple[Shade, ...]:
    """The colors ``colors`` (name, hex, family), each in one upper ``material``."""
    return tuple(sh(n, h, f, material) for n, h, f in colors)


NEW_STYLES: tuple[FootwearStyle, ...] = (
    # -- plimsolls: closure, canvas upper, school or adult
    FootwearStyle("KPLSCH", "Kids' School Plimsolls", "Little Fernby", _K, "plimsoll", 7.0,
                  "Plain canvas plimsolls for PE, with a hook and loop strap and a flat rubber sole.",
                  _in("canvas", _BLK, _WHT, _NAV, _BLU), KIDS_RUN, "Hook & Loop", "Rubber",
                  junior_price=9.0,
                  extra=(("use", "Use", "School"),)),
    FootwearStyle("WPLCNV", "Canvas Lace-Up Plimsolls", "Larkmoor", _W, "plimsoll", 12.0,
                  "Low canvas plimsolls with a reinforced toe cap and a flat vulcanised sole.",
                  _in("canvas", _WHT, _BLK, _RED, _YEL, _GRN, _BLU), W_ALL, "Lace-Up", "Rubber",
                  extra=(("use", "Use", "Adult"),)),
    FootwearStyle("MPLSLP", "Slip-On Canvas Plimsolls", "Harbour & Pine", _M, "plimsoll", 14.0,
                  "Easy canvas plimsolls with twin elastic gussets and a flat rubber sole.",
                  _in("canvas", _NAV, _BLK, _WHT, _RED), M_ALL, "Slip-On", "Rubber",
                  extra=(("use", "Use", "Adult"),)),
    # -- clogs: material, back strap or none, lined or not
    FootwearStyle("WCLEVA", "EVA Clogs with Back Strap", "Wrenfield", _W, "clog", 18.0,
                  "Light moulded clogs with ventilation holes and a pivoting back strap.",
                  _in("synthetic", _BLK, _WHT, _NAV, _GRN, _YEL, _RED), W_ALL, "Slip-On", "EVA foam",
                  extra=(("material", "Material", "EVA"), ("strap", "Strap", "Back strap"),
                         ("lined", "Lined", "No"))),
    FootwearStyle("MCLWOD", "Leather Topped Wooden Clogs", "Calderby & Lune", _M, "clog", 49.0,
                  "Traditional clogs with a smooth leather upper on a carved, hard-wearing wooden sole.",
                  _in("leather", ("Brown", "#6b4430", "brown"), _BLK, ("Tan", "#b07a45", "brown")),
                  M_ALL, "Slip-On", "Wood", heel_mm=35,
                  extra=(("material", "Material", "Wood"), ("strap", "Strap", "None"),
                         ("lined", "Lined", "No"))),
    FootwearStyle("WCLFLC", "Faux Fur Lined Clogs", "Hollinwray Knits", _W, "clog", 32.0,
                  "Suede clogs with a warm faux fur lining and a wooden sole.",
                  _in("suede", ("Chestnut", "#8a4b2a", "brown"), _BLK, ("Grey", "#9a9a9e", "grey")),
                  W_ALL, "Slip-On", "Wood", lining="Faux fur", heel_mm=40,
                  extra=(("material", "Material", "Wood"), ("strap", "Strap", "None"),
                         ("lined", "Lined", "Yes"))),
    # -- wedges: heel height, upper
    FootwearStyle("WWDESP", "Jute Espadrille Wedges", "Wrenfield", _W, "wedge", 28.0,
                  "Woven jute espadrille wedges with a rope-wrapped heel and an ankle tie.",
                  _in("jute", ("Natural", "#d8c08a", "cream"), _BLK, _NAV, _RED), W_ALL, "Ankle Strap",
                  "Rope", heel_mm=65),
    FootwearStyle("WWDSUE", "Suede Wedge Sandals", "Larkmoor", _W, "wedge", 39.0,
                  "Soft suede wedge sandals with a cork-look heel and an ankle strap.",
                  _in("suede", _BLK, ("Tan", "#b5835a", "brown"), _GRN, _BLU, _WHT), W_ALL, "Ankle Strap",
                  "Cork", heel_mm=80),
    FootwearStyle("WWDLTH", "Leather Cork Wedges", "Calderby & Lune", _W, "wedge", 45.0,
                  "Smooth leather wedges with a cork heel and an ankle strap that fastens at the back.",
                  _in("leather", ("Tan", "#a8703f", "brown"), _BLK, _WHT, _YEL), W_ALL, "Ankle Strap", "Cork",
                  heel_mm=55),
    # -- espadrilles: flat or wedge, canvas or jute
    FootwearStyle("WESFLT", "Canvas Flat Espadrilles", "Harbour & Pine", _W, "espadrille", 16.0,
                  "Flat canvas espadrilles with ankle ties and a braided rope sole.",
                  _in("canvas", _WHT, _NAV, _RED, _YEL, _GRN, _BLK), W_ALL, "Lace-Up", "Rope",
                  heel_mm=10, extra=(("heel_type", "Heel type", "Flat"),)),
    FootwearStyle("MESJUT", "Slip-On Jute Espadrilles", "Thistle & Wren", _M, "espadrille", 22.0,
                  "Slip-on espadrilles in woven jute on a braided rope sole.",
                  _in("jute", ("Natural", "#d8c08a", "cream"), _BLK, _NAV, _BLU), M_ALL, "Slip-On", "Rope",
                  heel_mm=10, extra=(("heel_type", "Heel type", "Flat"),)),
    FootwearStyle("WESWDG", "Canvas Wedge Espadrilles", "Larkmoor", _W, "espadrille", 30.0,
                  "Canvas espadrilles lifted on a rope-wrapped wedge, with ankle ties.",
                  _in("canvas", _WHT, _BLK, _RED, _BLU, _YEL), W_ALL, "Lace-Up", "Rope", heel_mm=45,
                  extra=(("heel_type", "Heel type", "Wedge"),)),
    # -- platform trainers: platform height, upper
    FootwearStyle("WPTLTH", "Chunky Leather Platform Trainers", "Larkmoor", _W, "platform_trainer", 55.0,
                  "Leather trainers on a chunky platform sole with a padded collar.",
                  _in("leather", _WHT, _BLK, ("Blush", "#e8b9b3", "pink"), _RED, _BLU), run("3", "8", 7.5),
                  "Lace-Up", "Rubber", heel_mm=50, trending=True,
                  extra=(("platform_height", "Platform height", 50, "MMT"),)),
    FootwearStyle("WPTCNV", "Canvas Platform Trainers", "Wrenfield", _W, "platform_trainer", 32.0,
                  "Low canvas trainers on a flatform sole, with a reinforced toe cap.",
                  _in("canvas", _WHT, _BLK, _RED, _YEL, _GRN, _BLU), W_ALL, "Lace-Up", "Rubber",
                  heel_mm=35, extra=(("platform_height", "Platform height", 35, "MMT"),)),
    FootwearStyle("WPTMSH", "Mesh Platform Trainers", "Stridewell", _W, "platform_trainer", 48.0,
                  "Breathable mesh trainers on a thick foam platform.",
                  _in("mesh", _WHT, _BLK, ("Lilac", "#b9a3d6", "pink"), _GRN), W_ALL, "Lace-Up", "EVA foam",
                  heel_mm=60, extra=(("platform_height", "Platform height", 60, "MMT"),)),
    # -- mules: heel, toe
    FootwearStyle("WMLFLT", "Flat Leather Mules", "Calderby & Lune", _W, "mule", 35.0,
                  "Backless flat mules in smooth leather with a closed toe and a padded footbed.",
                  _in("leather", _BLK, _WHT, ("Tan", "#b07a45", "brown"), _RED, _BLU), W_ALL, "Slip-On",
                  "Leather", heel_mm=5,
                  extra=(("heel_type", "Heel type", "Flat"), ("toe_style", "Toe style", "Closed"))),
    FootwearStyle("WMLBLK", "Suede Block Heel Mules", "Larkmoor", _W, "mule", 42.0,
                  "Open-toe suede mules on a steady block heel.",
                  _in("suede", _BLK, ("Camel", "#b5835a", "brown"), _GRN, _YEL), W_ALL, "Slip-On",
                  "Leather", heel_mm=60,
                  extra=(("heel_type", "Heel type", "Block"), ("toe_style", "Toe style", "Open"))),
    FootwearStyle("WMLKIT", "Kitten Heel Mules", "Wrenfield", _W, "mule", 38.0,
                  "Closed-toe mules on a slim kitten heel, with a stitched vamp.",
                  _in("leather", _BLK, _WHT, _RED, _NAV), W_ALL, "Slip-On", "Leather", heel_mm=35,
                  toe="Pointed",
                  extra=(("heel_type", "Heel type", "Kitten"), ("toe_style", "Toe style", "Closed"))),
    # -- jelly shoes: sandal or ballet, glitter
    FootwearStyle("KJLSND", "Kids' Glitter Jelly Sandals", "Little Fernby", _K, "jelly", 11.0,
                  "Glittery moulded jelly sandals with a hook and loop strap, for splashing about.",
                  _in("synthetic", ("Pink", "#e88aa8", "pink"), _RED, _BLU, _GRN, _YEL), KIDS_RUN,
                  "Hook & Loop", "Rubber", junior_price=13.0,
                  extra=(("jelly_style", "Style", "Sandal"), ("glitter", "Glitter", "Yes"))),
    FootwearStyle("WJLBAL", "Jelly Ballet Flats", "Thistle & Wren", _W, "jelly", 14.0,
                  "Soft moulded jelly ballet flats with a perforated vamp and a flexible sole.",
                  _in("synthetic", ("Pink", "#e88aa8", "pink"), _BLK, _WHT, _BLU, _YEL), W_ALL, "Slip-On",
                  "Rubber", extra=(("jelly_style", "Style", "Ballet"), ("glitter", "Glitter", "No"))),
    FootwearStyle("WJLGLT", "Glitter Buckle Jelly Sandals", "Wrenfield", _W, "jelly", 16.0,
                  "Moulded jelly sandals flecked with glitter, with a buckled strap.",
                  _in("synthetic", ("Silver", "#c7c9cc", "silver"), _BLK, _RED, _GRN, _YEL), W_ALL,
                  "Buckle", "Rubber",
                  extra=(("jelly_style", "Style", "Sandal"), ("glitter", "Glitter", "Yes"))),
    # -- barefoot shoes: sole thickness, zero drop
    FootwearStyle("MBFTRL", "Zero Drop Barefoot Trainers", "Stridewell", _M, "barefoot", 75.0,
                  "Flexible mesh trainers with a wide toe box and a thin, zero drop sole.",
                  _in("mesh", _BLK, _WHT, _BLU, _GRN), run("6", "12", 11, "men"), "Lace-Up", "Rubber",
                  extra=(("sole_thickness", "Sole thickness", 4, "MMT"), ("drop", "Heel drop", "0mm"))),
    FootwearStyle("WBFWID", "Wide Toe Barefoot Shoes", "Harbour & Pine", _W, "barefoot", 68.0,
                  "Leather barefoot shoes with a foot-shaped toe box, a hook and loop strap and a 3 mm sole.",
                  _in("leather", _BLK, _WHT, ("Tan", "#b07a45", "brown"), _RED), W_ALL, "Hook & Loop",
                  "Rubber",
                  extra=(("sole_thickness", "Sole thickness", 3, "MMT"), ("drop", "Heel drop", "0mm"))),
    FootwearStyle("KBFKID", "Kids' Barefoot Shoes", "Little Fernby", _K, "barefoot", 34.0,
                  "Bendy barefoot shoes for growing feet, with a wide toe box and a thin zero drop sole.",
                  _in("synthetic", _BLK, _WHT, _BLU, _GRN, _YEL), KIDS_RUN, "Hook & Loop", "Rubber",
                  junior_price=38.0,
                  extra=(("sole_thickness", "Sole thickness", 5, "MMT"), ("drop", "Heel drop", "0mm"))),
)  # fmt: skip

FOOTWEAR: tuple[FootwearStyle, ...] = (*WOMENS, *MENS, *KIDS_STYLES, *NEW_STYLES)


@functools.cache
def _ranked() -> tuple[dict, ...]:
    """Every footwear style's document, ranked by sales among footwear and badged."""
    out = [s.doc() for s in FOOTWEAR]
    ranked = sorted(out, key=lambda d: (-d["sold_last_5_days"], d["product_id"]))
    rank = {d["product_id"]: n for n, d in enumerate(ranked, 1)}
    out = [{**d, "bestseller_rank": rank[d["product_id"]]} for d in out]
    return tuple({**d, "badges": badges(d)} for d in out)


def docs() -> list[dict]:
    """Every footwear style's document, ranked by sales among footwear and badged. The caller
    owns the copies: the build edits a document in place."""
    return copy.deepcopy(list(_ranked()))


# ==========================================================================
# The spec row (gen#427)
# ==========================================================================


@dataclass(frozen=True)
class FootwearRow(Row):
    """A footwear style as a type spec's row, the way ``LRow`` carries a third SKU axis.

    A shoe is not a plain ``Row``: its sizes are three systems read from one chart per audience
    and its upper is a material per color, so :class:`FootwearStyle` stays the one place a style
    is stated. The row holds it, takes the :class:`~breadth_rows.Row` fields the registry reads
    (code, department, type, brand, colors) from it, and overrides :meth:`skus` and :meth:`doc`
    to be the style's own. Its id is ``FTW-`` and the code, not ``BRD-``.
    """

    style: FootwearStyle | None = None

    def __post_init__(self) -> None:
        if self.style is None:
            raise ValueError(f"{self.code}: a footwear row holds its FootwearStyle")

    @classmethod
    def of(cls, style: FootwearStyle) -> FootwearRow:
        ptype, nodes, _, _ = TYPES[style.kind]
        return cls(
            style.code, style.title, style.brand, "Footwear", (ROOTS[style.gender], *nodes),
            ptype, style.price, "shoe", style.description, tuple(c for c, _, _ in style.colors),
            audience="kids" if style.gender == "kids" else "adult", style=style,
        )  # fmt: skip

    @property
    def product_id(self) -> str:
        return f"FTW-{self.code}"

    def skus(self) -> list[dict]:
        assert self.style is not None
        return self.style.skus()

    def doc(self) -> dict:
        """The style's document as :func:`docs` builds it (its rank among all footwear)."""
        return next(copy.deepcopy(d) for d in _ranked() if d["product_id"] == self.product_id)


def footwear_spec(key: str, product_type: str, homes: tuple[Home, ...] = ()) -> TypeSpec:
    """The :class:`~type_registry.TypeSpec` of one shoe type: its styles of :data:`FOOTWEAR`, which
    the scaled build may derive from (as it did when they were authored samples). The apparel
    decoys of the type stay planned in :mod:`decoy_apparel`."""
    rows = tuple(FootwearRow.of(s) for s in FOOTWEAR if TYPES[s.kind][0] == product_type)
    brands = dict.fromkeys(r.brand for r in rows)
    return TypeSpec(
        key=key,
        department="Footwear",
        product_type=product_type,
        rows=rows,
        derivable=True,
        owners=tuple((b, BRAND_OWNER[b]) for b in brands),
        homes=homes,
    )


# ==========================================================================
# The boots row: products that say "boot" more than a boot does
# ==========================================================================

BOOTS = dz.Row(
    "Complements and accessories", "boots", "a pair of boots",
    lambda d: "Boots" in d["category_path"],
    "category intent: Boots",
    (
        dz.Distractor(dz.product(
            "BOOTORG", "Car Boot Organiser", "Brackenmere Home", "Automotive",
            ("Automotive", "Interior", "Car Boot Organisers"), 18.0,
            "A collapsible car boot organiser with three compartments. Keeps shopping upright "
            "in the boot and folds flat when the boot is full.",
            drawing("box_wide", cw("Charcoal", "#3f4247"), "Boot Tidy"),
            (("color", "Color", "Charcoal"),),
        ), "category intent: Boots (a car item never answers a footwear word)"),
        dz.Distractor(dz.product(
            "BOOTPOL", "Boot Polish & Brush Kit", "Calderby & Lune", "Footwear",
            ("Mens", "Accessories", "Shoe Care"), 12.0,
            "Wax boot polish in black, brown and neutral with a horsehair brush. Feeds leather "
            "boots and keeps boots supple.",
            drawing("tin", cw("Black", "#2a2a2e", "solid", "#c9a24a"), "Polish"),
        ), "product-type demotion: shoe care below boots"),
        dz.Distractor(dz.product(
            "BOOTSOK", "Welly Boot Socks with Fold-Over Cuff, Thick Knit", "Hollinwray Knits", "Clothing",
            ("Womens", "Socks", "Boot Socks"), 9.0,
            "Thick knitted boot socks with a fold-over cuff that shows above welly boots. "
            "Warm in boots all winter.",
            drawing("boot_sock", cw("Oat", "#d9cdb4", "stripe", "#8a6b4a")),
            (("color", "Color", plain("Oat")),),
        ), "department boost: Footwear above Clothing"),
    ),
)  # fmt: skip


def catalog() -> list[dict]:
    """The text corpus the boots row is checked over: round 4, footwear, the planted three."""
    return [*dz.corpus(), *docs(), *(x.doc for x in BOOTS.distractors)]
