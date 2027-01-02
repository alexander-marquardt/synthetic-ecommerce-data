"""Camping, swimming, yoga and ball-sport products fill half of their picture, drawn textured
(#1202, slice 3).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 3 is ten shapes of ``kit_sports`` and ``kit_swim_picnic``: a yoga mat, a kickboard, a
picnic blanket, a camping
lantern, a tennis racket, a camping chair, swim armbands, a baseball, a resistance band and a
swim cap.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    kit_swim_picnic,
    scale,
)

#: Each (product type, shape) this test holds, and the fewest SKUs the built templates hold of
#: it, so an emptied type cannot pass unseen.
TYPES = {
    ("Yoga Mat", "yoga_mat"): 21,
    ("Kickboard", "kickboard"): 16,
    ("Picnic Blanket", "picnic_blanket"): 20,
    ("Camping Lantern", "lantern"): 20,
    ("Tennis Racket", "tennis_racket"): 20,
    ("Camping Chair", "camp_chair"): 8,
    ("Swim Armbands", "swim_armbands"): 16,
    ("Baseball", "baseball"): 8,
    ("Resistance Band", "resistance_band"): 24,
    ("Swim Cap", "swim_cap"): 8,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured. "none": a SKU that names no form draws the shape's default.
FORMS = {
    "yoga_mat": ("state", {"flat", "rolled", "none"}),
    "kickboard": ("grips", {"none", "cutouts"}),
    "picnic_blanket": ("backing", {"plain", "waterproof"}),
    "lantern": ("style", {"led", "collapsible"}),
    "tennis_racket": ("strings", {"open", "dense"}),
    "camp_chair": ("arms", {"no", "yes"}),
    "swim_armbands": ("chambers", {"two", "three"}),
    "baseball": ("cover", {"leather", "synthetic"}),
    "resistance_band": ("form", {"loop", "tube"}),
    "swim_cap": ("material", {"silicone", "lycra"}),
}
FLOOR = 0.50


def _templates(pair: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == pair]
    assert found, f"no built template is {pair}"
    return found


def _form(rec: dict, sku: dict) -> str:
    params = export.drawing_spec(rec, sku)["drawing"].get("params") or {}
    return str(params.get(FORMS[rec["drawing"]["shape"]][0], "none")).lower()


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_half_textured_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked, forms = [], 0, set()
    for rec in _templates(pair):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            form = _form(rec, sku)
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            forms.add(form)
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


# The forms' own parts, pinned so a swapped branch is caught (#1202).

PAINT = kit.Fill("solid", "#123456", "#654321")


@pytest.mark.parametrize(("grips", "holes"), [("none", 0), ("cutouts", 2)])
def test_a_kickboard_with_cutouts_has_two_hand_holes(grips, holes):
    svg = kit.render("kickboard", PAINT, params={"grips": grips})
    assert svg.count('class="hand-hole"') == holes, grips


@pytest.mark.parametrize(("chambers", "seams"), [("two", 2), ("three", 4)])
def test_each_armband_of_the_pair_shows_its_chamber_seams(chambers, seams):
    svg = kit.render("swim_armbands", PAINT, params={"chambers": chambers})
    assert svg.count('class="chamber-seam"') == seams, chambers


@pytest.mark.parametrize(("strings", "count"), [("open", 16), ("dense", 22)])
def test_a_dense_racket_has_more_strings_than_an_open_one(strings, count):
    svg = kit.render("tennis_racket", PAINT, params={"strings": strings})
    assert svg.count('class="string"') == count, strings


@pytest.mark.parametrize("strings", ["open", "dense"])
def test_the_background_shows_through_a_rackets_open_throat(strings):
    """Down the racket's axis from its head (drawn at 45 degrees about the sheet's center) the
    paint stops once, at the throat, and starts again where the throat joins the grip."""
    svg = kit.render("tennis_racket", PAINT, params={"strings": strings})
    painted = []
    for down in range(40, 180, 4):
        x, y = 200 - down * 0.5**0.5, 200 + down * 0.5**0.5
        painted.append(pf.measure(svg, (x - 2, y - 2, x + 2, y + 2)).cover > 0)
    gap = painted.count(False)
    assert gap >= 3, f"{strings}: no opening between the head and the grip"
    first = painted.index(False)
    assert painted == [True] * first + [False] * gap + [True] * (len(painted) - first - gap)
    assert painted[-1], f"{strings}: the grip is not drawn below the throat"


@pytest.mark.parametrize(("form", "handles"), [("loop", 0), ("tube", 2)])
def test_only_a_tube_band_has_handles(form, handles):
    svg = kit.render("resistance_band", PAINT, params={"form": form})
    assert svg.count('class="handle"') == handles, form


@pytest.mark.parametrize(
    ("cover", "raised", "pebbled"), [("leather", 0, False), ("synthetic", 2, True)]
)
def test_a_synthetic_baseball_has_raised_seams_over_a_pebbled_skin(cover, raised, pebbled):
    svg = kit.render("baseball", PAINT, params={"cover": cover})
    assert svg.count('stroke-width="9"') == raised, cover
    assert ("l.1,0" in svg) is pebbled, cover


@pytest.mark.parametrize(("backing", "layers"), [("plain", 0), ("waterproof", 10)])
def test_a_waterproof_blanket_shows_its_glossy_backing_under_each_layer(backing, layers):
    svg = kit.render("picnic_blanket", PAINT, params={"backing": backing})
    assert svg.count("#8fb4c4") == layers, backing


@pytest.mark.parametrize(("pattern", "checks", "bands"), [("solid", 5, 6), ("gingham", 0, 0)])
def test_only_a_solid_blanket_draws_its_own_check(pattern, checks, bands):
    """A solid blanket is checked by the drawing (five layers' columns, their bands and the top's);
    a patterned one shows its own fill."""
    svg = kit.render("picnic_blanket", kit.Fill(pattern, "#123456", "#654321"))
    assert (svg.count('stroke-width="18"'), svg.count('stroke-width="14"')) == (checks, bands)


def test_only_a_lycra_cap_is_stitched_and_only_a_waterproof_blanket_shows_its_backing() -> None:
    fill = kit.Fill(base="#c8312e")

    def drawn(shape, **params: str) -> str:
        return "".join(shape("#c8312e", fill, None, **params))

    assert "stroke-dasharray" in drawn(kit_swim_picnic.swim_cap, material="lycra")
    assert "stroke-dasharray" not in drawn(kit_swim_picnic.swim_cap, material="silicone")
    backing = "M150,350 L300,350"
    assert backing in drawn(kit_swim_picnic.picnic_blanket, backing="waterproof")
    assert backing not in drawn(kit_swim_picnic.picnic_blanket, backing="plain")
