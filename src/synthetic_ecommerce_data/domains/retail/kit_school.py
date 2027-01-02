"""School uniform shapes for the retail drawing kit (gen#205): eight shapes, each its own.

==============  ===========================================  ==========================
shape           draws                                        params
==============  ===========================================  ==========================
school_trousers pressed trousers with a crease down each     fit (regular, slim, plus),
                leg, two pockets, a fly and belt loops: a    length (regular, longer)
                single pair folded over at the knee, a
                pack's pairs flat, side by side
school_skirt    a waistband over knife pleats, a plain       style (pleated, a_line,
                A-line with darts and a side zip, or a kilt  kilt), length (knee, midi)
                that wraps, with a pin, a fringe and a
                buckled strap
school_pinafore a squared bib on two buttoned straps, or a   style (pinafore,
                jumper dress with a scoop neck and no        jumper_dress)
                straps, over a pleated skirt
school_shirt    a collared, buttoned shirt with long or      sleeve (long, short)
                short sleeves, a chest pocket and a tail
school_polo     a ribbed polo collar over a two-button       sleeve (short, long)
                placket, ribbed cuffs and a split hem
school_socks    ribbed socks, or tights: a pack fans its     height (ankle, knee, tights)
                ankle socks and lays knee socks and tights
                side by side
school_blazer   a two-button jacket with lapels, a satin     fit (regular, slim, plus),
                lining, flap pockets and a chest pocket,     badge (outline, none)
                which shows the outline of a sewn-on badge
                when badge-ready
pe_shorts       a gathered elastic waist with a drawcord     leg (short, mid)
                and wide legs with piping and a stitched
                hem
==============  ===========================================  ==========================

The drawings are in :mod:`kit_textured_school` (gen#1204); this module registers them.

What a drawing shows is what the record states, and a test reads it back from the marks: the leg
width is the group ``leg-<fit>``, the hem ``hem-<length>``, a pocket is a ``pocket`` group, a fold
a ``pleat`` group, a strap a ``strap`` group, a button a ``button`` group, a rib a ``rib`` group,
a sock's height ``height-<height>``, a blazer's badge a ``badge`` group and a pack item a
``pack-item`` group. A drawing never prints a size, an age or a pack count as text: a style's
sizes share one image per colorway. Every param is a string with a default, so each shape also
draws bare.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import register
from synthetic_ecommerce_data.domains.retail.kit_textured_school import (
    BLAZER_HEM,
    PE_LONG,
    SHAPES,
    SOCK_LEG,
)

__all__ = ["BLAZER_HEM", "PE_LONG", "SHAPES", "SOCK_LEG"]

register(SHAPES)
