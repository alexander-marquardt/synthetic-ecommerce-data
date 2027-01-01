"""Swimwear shapes for the retail drawing kit (gen#212).

Each type of :mod:`swimwear_rows` has its own drawing: the kit's ink outline and the record's
fill on the garment, so a shopper tells a swimsuit from a tankini, a bikini top from its bottoms
and a changing robe from a kaftan at thumbnail size. The drawings are in
:mod:`kit_textured_swimwear` (gen#1200); this module lists what they show and registers them.

================  ==================================================  ==========================
shape             draws                                               params
================  ==================================================  ==========================
swimsuit          one piece: scoop, plunge, halter or one shoulder    cut, tummy, padded, leg
bikini_top        triangle, bandeau, balcony or underwired top        top_shape, padded
bikini_bottoms    briefs at a high, mid or low rise, tied or not      rise, tie_side
tankini           a swim top: crop, hip or long, three supports       length, support
swim_shorts       trunks: short, mid or long, drawstring or elastic   length, waist
kids_swimsuit     a child's one piece, sleeveless to long sleeved     sleeve, upf, nappy
swim_bottoms      plain briefs, bikini cut or high-waisted            cut
cover_up          a kaftan: mini, midi or maxi, with wide sleeves     length, fabric
changing_robe     a hooded robe: hip, knee or full, two linings       length, lining, waterproof
================  ==================================================  ==========================

A drawing never prints a size. What a row states and the drawing can count is drawn as that
many marked groups (``tests/test_retail_swimwear_212.py`` counts them per record): ``cup``,
``underwire``, ``strap``, ``tie``, ``ruching``, ``band``, ``waistband``, ``leg-opening``,
``shelf-band``, ``leg``, ``drawstring``, ``elastic``, ``sleeve``, ``upf-badge``, ``leg-band``,
``hood``, ``lining``, ``storm-flap``. Every param is a string with a
default, so each shape also draws bare.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import register
from synthetic_ecommerce_data.domains.retail.kit_textured_swimwear import (
    bikini_bottoms,
    bikini_top,
    changing_robe,
    cover_up,
    kids_swimsuit,
    swim_bottoms,
    swim_shorts,
    swimsuit,
    tankini,
)

register(
    {"swimsuit": swimsuit, "bikini_top": bikini_top, "bikini_bottoms": bikini_bottoms,
     "tankini": tankini, "swim_shorts": swim_shorts, "kids_swimsuit": kids_swimsuit,
     "swim_bottoms": swim_bottoms, "cover_up": cover_up, "changing_robe": changing_robe},
)  # fmt: skip

SHAPES = ("swimsuit", "bikini_top", "bikini_bottoms", "tankini", "swim_shorts", "kids_swimsuit",
          "swim_bottoms", "cover_up", "changing_robe")
