"""A pack's picture shows the count its record states, once (gen#1517).

A drawing that is told the pack (``pack_size``) and shows that many pieces must not be laid out
again by ``pack_copies``: a 12 pack of eggs was served as twelve boxes of twelve. The checks read
the served picture of every shape the store sells in a count, so a new kind that draws its own
count and is not in ``pack_copies.SELF_DRAWN_SHAPES`` fails with no line added here.
"""

from __future__ import annotations

import re
import sys
from functools import cache
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import picture_fill_1129 as picture_fill  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    pack_copies,
    scale,
)

#: The drawing params that state a pack's count, and the leading number each states it with.
STATES_THE_COUNT = ("pack_size", "units_per_pack", "pairs", "pack")
LEADING = re.compile(r"\d+(?=\s*(?:x|pack|bags)\b|$)", re.IGNORECASE)
#: The kinds that draw a box, tray or bag of N pieces, each piece a ``class="item"`` group.
PIECE_SHAPES = ("bagel_bag", "burger_pack", "egg_carton", "flatbread_pack", "pastry_tray")

Pack = tuple[dict, dict]


@cache
def packs() -> dict[tuple[str, int, str], Pack]:
    """One SKU per shape, count and own flavor, of every pack of 2 or more the store sells."""
    found: dict[tuple[str, int, str], Pack] = {}
    for rec in scale.templates():
        for sku in rec["skus"]:
            n = pack_copies.count(rec, sku)
            if n > 1:
                key = (rec["drawing"]["shape"], n, str(sku.get("flavor", "")))
                found.setdefault(key, (rec, sku))
    return found


def _item(rec: dict, sku: dict, count: int | None = None) -> str:
    """The one drawing the SKU's picture is made from, told ``count`` in place of its own."""
    drawing = export.colorway_drawing(rec, sku)
    params = pack_copies.one_item(drawing["shape"], dict(drawing.get("params") or {})) or {}
    if count is not None:
        for key in STATES_THE_COUNT:
            if key in params:
                params[key] = LEADING.sub(str(count), str(params[key]), count=1)
    fill = kit.Fill("solid", "#888888")
    return kit.render(drawing["shape"], fill, label="x", params=params)


def _draws_its_count(rec: dict, sku: dict) -> bool:
    """Whether the SKU's one drawing changes, or cannot be drawn, when its pack holds another
    count: then the drawing shows the count itself."""
    own = _item(rec, sku)
    for other in (1, 2, pack_copies.count(rec, sku) + 1):
        try:
            if other != pack_copies.count(rec, sku) and _item(rec, sku, other) != own:
                return True
        except (KeyError, ValueError, ZeroDivisionError, IndexError):  # a size it has no look for
            return True
    return False


def test_a_drawing_that_shows_its_count_is_never_laid_out_again():
    sold = packs()
    assert len({shape for shape, _, _ in sold}) >= 80, "the store sells many shapes in packs"
    twice = sorted(
        {
            (rec["product_type"], shape)
            for (shape, _, _), (rec, sku) in sold.items()
            if pack_copies.copies(rec, sku) > 1 and _draws_its_count(rec, sku)
        }
    )
    assert twice == [], "add each shape to pack_copies.SELF_DRAWN_SHAPES"


def test_the_rule_sees_the_drawings_that_show_their_count():
    """The check above would pass unseen if no drawing were told its count."""
    told = {shape for (shape, _, _), (rec, sku) in packs().items() if _draws_its_count(rec, sku)}
    assert {"beer", "false_nails", "soft_drink", "yogurt", *PIECE_SHAPES} <= told


def test_every_pack_of_marked_pieces_shows_the_count_its_record_states():
    """Each drawn piece is a ``class="item"`` group, and each copy of a drawing repeats them."""
    seen = set()
    sold = packs()
    assert sold, "the store sells packs"
    for (shape, n, flavor), (rec, sku) in sold.items():
        svg = image_release.render(rec, sku).decode()
        pieces = svg.count('class="item"')
        if not pieces:
            continue
        seen.add(shape)
        drawn = pieces * max(1, svg.count('class="pack-copy"'))
        assert drawn == n, f"{shape}, {flavor}: {n} stated, {drawn} drawn"
    assert set(PIECE_SHAPES) <= seen


@pytest.mark.parametrize("shape", PIECE_SHAPES)
def test_every_served_pack_fills_half_of_its_picture(shape):
    sold = {key: pack for key, pack in packs().items() if key[0] == shape}
    assert len({n for _, n, _ in sold}) == 3, "each kind is sold in three counts"
    for (_, n, flavor), (rec, sku) in sold.items():
        assert pack_copies.copies(rec, sku) == 1, (n, flavor)
        svg = image_release.render(rec, sku, styled=False)
        assert picture_fill.measure(svg, picture_fill.TURN_AREA).cover >= 0.5, (n, flavor)
