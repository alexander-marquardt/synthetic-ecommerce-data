"""Party supplies for the retail drawing kit (gen#966): balloons and bunting. The drawings are
:mod:`kit_textured_party`'s (gen#1194); this module registers them.

=======  ===============================================  =======================================
shape    draws                                            params
=======  ===============================================  =======================================
balloon  a balloon on its ribbon: by ``style`` a latex    style (latex, foil, confetti), finish
         oval with its tied knot, a round foil one with   (matte, pearl, metallic, clear)
         a crimped seal, or a clear one holding confetti
         in the color; ``finish`` sets its sheen
bunting  a length of bunting hung in four swags: by      flag (pennant, square, scalloped),
         ``flag`` pointed, square or round-bottomed       material (paper, fabric, felt)
         flags in the color, every second one a tint;
         ``material`` draws stitching or a felt edge
=======  ===============================================  =======================================

Each param's values are the lower-cased attribute values of the spec rows, so a derived style
that changes a balloon's ``style`` or a bunting's ``flag`` draws what it states (gen#512).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import register
from synthetic_ecommerce_data.domains.retail.kit_textured_party import balloon, bunting

SHAPES = {"balloon": balloon, "bunting": bunting}
register(SHAPES)
