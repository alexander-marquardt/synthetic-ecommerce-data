"""A beauty pack draws its own size: a tube, a bottle, a tub, a sachet, a stick (#1207).

Each of these stands at just over half the product area at its natural size, and a factor would
take its smaller sizes under: a single sheet mask beside a pack of ten took 0.6, which drew it at
15%, and a single deodorant beside a pack of three took 0.69. So they take none, and each size is
drawn at the full size its outline allows; the size is in the title. The eye patches' jar is not
here: it fills over half at every size it sells.
"""

from __future__ import annotations

SELF_SIZED = (
    "primer",
    "setting_spray",
    "serum",
    "face_mask",
    "body_mist",
    "aftershave",
    "talc",
    "sun_cream",
    "facial_cleanser",
    "deodorant",
    "nail_polish",
)
