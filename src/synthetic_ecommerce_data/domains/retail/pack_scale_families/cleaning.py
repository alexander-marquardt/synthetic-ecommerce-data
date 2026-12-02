"""A cleaning pack keeps half its product area at every size it sells (``kit_cleaning``, gen#1213).

A detergent or softener jug and a twin rim block paint over half the product area at their
natural size (72%, 59% and 64%), but the general floor of 0.6 drew a 1.5L detergent at a third of
it. Each takes its own floor, the smallest factor that keeps it over half: a softener at 59% needs
0.93, a twin rim block at 64% needs 0.89.

A squeeze bottle and a toilet cleaner's angled bottle are narrower than half the area's width at
its full height, so even their natural size paints under half (their floors are named in
``tests/test_fill_cleaning_1213.py``). A factor would only take them further under, so they take
none, and each size is drawn at the full height its outline allows.
"""

from __future__ import annotations

SELF_SIZED = ("squeeze_bottle", "angled_bottle")
FLOORS = {"jug": 0.93, "rim_block": 0.89}
