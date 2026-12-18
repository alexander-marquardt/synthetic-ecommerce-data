"""A personal care product draws its own size: a bottle, a tube, a can, a toothbrush (#1207).

A shampoo, a conditioner and a body wash bottle stand in three-quarter view at just over half
the product area at their natural size (51%); a 250ml bottle beside a 500ml one took a factor of
0.69, which drew it at a quarter. A toothbrush, a toothpaste tube and a shave gel can are
narrower than half the area at their full length, so even their natural size paints under half
(their floors are named in ``tests/test_personal_care_fill_1207.py``). A factor would only take
each further under, so they take none, and each size is drawn at the full size its outline
allows.
"""

from __future__ import annotations

SELF_SIZED = ("wash_bottle", "body_wash_bottle", "toothbrush", "toothpaste", "shave_gel_can")
