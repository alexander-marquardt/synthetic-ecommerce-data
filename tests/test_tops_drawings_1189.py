"""What each top, tee, shirt, blouse, polo and knit shows of its record (gen#1189, slice 3).

Drawn without a build. :mod:`top_looks` reads a garment's marks off its record, and
``kit_textured_tops``, ``kit_textured_knits`` and ``kit_textured_shirts`` draw them in the cloth of
``tops_cloth``. Each drawing was looked at, and ``tests/data/top_forms_1189.json`` pins it: a
changed one fails here. After looking at the new pictures, write the pins again with
``uv run python tests/test_tops_drawings_1189.py``. ``tests/test_tops_fill_1189.py`` measures every
SKU's fill."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import (
    house_styles,
    kit,
    kit_textured_knits,
    kit_textured_shirts,
    kit_textured_tops,
    sheet_extent,
    textured_looks,
    top_looks,
    tops_cloth,
)

PINS = Path(__file__).parent / "data" / "top_forms_1189.json"
BLUE, NAVY, CREAM = "#2f6db5", "#1d2a4a", "#efe4cf"
SHAPES = {look: shape for (_, shape), look in top_looks.LOOKS.items() if shape != "tshirt"}
SHAPES["tee"] = "tshirt"
SLEEVES = ("sleeveless", "short", "three_quarter", "long")
CUFFED = SLEEVES[1:]

#: Every form a record can ask for, and the cloths and trims that change what is drawn on it.
FORMS: list[tuple[str, dict[str, str]]] = [
    *[
        ("top", {"neckline": n, "sleeve": s, "cut": c})
        for n in kit_textured_tops.NECKS
        for s in SLEEVES
        for c in ("", "cropped")
    ],
    *[("top", {"neckline": "halter", "sleeve": "sleeveless", "cut": c}) for c in ("", "cropped")],
    *[
        ("top", {"neckline": n, "sleeve": "sleeveless", "cut": "camisole", "cloth": "satin"})
        for n in ("scoop", "v_neck", "square")
    ],
    *[("top", {"neckline": "v_neck", "sleeve": s, "cut": "tunic"}) for s in CUFFED],
    *[("top", {"neck": "collared", "sleeve": s}) for s in CUFFED],
    *[("top", {"trim": t}) for _, t in top_looks._TRIMS],
    *[("top", {"cloth": c}) for c in tops_cloth.WEAVES],
    *[("tee", {"cut": c}) for c in ("", *(c for _, c in top_looks._TEES))],
    *[("tee", {"cloth": c}) for c in ("breton", "waffle")],
    *[
        ("jumper", {"neckline": n, "sleeve": s})
        for n in kit_textured_tops.NECKS
        for s in ("long", "three_quarter")
    ],
    *[
        ("jumper", {"neckline": n, "sleeve": s})
        for n in ("crew", "v_neck")
        for s in ("sleeveless", "short")
    ],
    ("jumper", {"neck": "collared"}),
    ("jumper", {"cloth": "cable"}),
    ("jumper", {"cloth": "fine"}),
    *[("jumper", {"neckline": "roll_neck", "close": c}) for c in ("half_zip", "quarter_zip")],
    *[
        ("cardigan", {"neckline": n, "cut": c})
        for n in ("v_neck", "crew")
        for c in ("", "cropped", "longline")
    ],
    ("cardigan", {"sleeve": "three_quarter"}),
    ("cardigan", {"neck": "shawl"}),
    ("cardigan", {"neckline": "roll_neck", "close": "zip"}),
    *[("polo", {"trim": t}) for t in ("", "tipped", "buttoned")],
    *[
        ("shirt", {"collar": c, "arm": a})
        for c in ("classic", *top_looks._COLLARS.values())
        for a in ("long", "short")
    ],
    *[("shirt", {"pocket": p}) for p in ("one", "two")],
    *[("blouse", {"arm": a}) for a in ("long", "three_quarter", "short", "lantern")],
    *[("blouse", {"front": f}) for f in ("pleats", "ruffle")],
    ("blouse", {"collar": "bow", "cloth": "satin"}),
    ("blouse", {"pocket": "one"}),
]
IDS = [f"{look}-{'-'.join(v for v in marks.values() if v) or 'plain'}" for look, marks in FORMS]


def _draw(look: str, marks: dict[str, str], base: str = BLUE, **fill) -> str:
    params = {"look": look} | {k: v for k, v in marks.items() if v}
    return kit.render(SHAPES[look], kit.Fill("solid", base, **fill), params=params)


def _pin(form: tuple[str, dict[str, str]]) -> str:
    """The digest of a form's drawing on a pale and on a dark cloth; a form that cannot be drawn
    gives its error, so the pins name every such form at once."""
    try:
        drawn = "".join(_draw(*form, c) for c in (CREAM, NAVY))
    except (AttributeError, KeyError, TypeError) as error:
        return f"not drawn: {error!r}"
    return hashlib.sha256(drawn.encode()).hexdigest()[:16]


def _pins() -> dict[str, str]:
    return {name: _pin(form) for name, form in zip(IDS, FORMS, strict=True)}


def _box(svg: str) -> tuple[float, float, float, float]:
    """What the garment covers, without the sheet and its ground shadow."""
    bare = re.sub(r'<rect width="400".*?/>|<rect x="6".*?/>|<ellipse class="ground".*?/>', "", svg)
    box = sheet_extent.reach(bare)
    assert box
    return box


def _ratio(look: str, marks: dict[str, str]) -> float:
    x0, y0, x1, y1 = _box(_draw(look, marks))
    return (y1 - y0) / (x1 - x0)


def test_every_form_has_a_name_of_its_own_and_each_look_a_form():
    assert len(set(IDS)) == len(IDS) >= 150
    assert {look for look, _ in FORMS} == set(top_looks.LOOKS.values())


def test_a_form_keeps_the_drawing_that_was_looked_at():
    looked_at = json.loads(PINS.read_text())
    drawn = _pins()
    assert set(drawn) == set(looked_at)
    changed = [name for name, pin in drawn.items() if looked_at[name] != pin]
    assert changed == [], "look at each, then write the pins again (the module's docstring)"


def test_no_two_forms_are_drawn_alike():
    """A neckline, a sleeve, a collar, a cloth or a trim each changes the picture. Only the plain
    jersey top is named twice."""
    named: dict[str, list[str]] = {}
    for name, form in zip(IDS, FORMS, strict=True):
        named.setdefault(_draw(*form), []).append(name)
    assert len(named) >= 150
    assert [names for names in named.values() if len(names) > 1] == [
        ["top-crew-short", "top-jersey"]
    ]


@pytest.mark.parametrize("form", FORMS, ids=IDS)
def test_a_garment_is_lit_lies_on_one_shadow_and_stays_in_its_room(form):
    svg = _draw(*form)
    assert svg.count('class="ground"') == 1
    assert 'stop-color="#ffffff"' in svg and 'stop-color="#000000"' in svg
    x0, y0, x1, y1 = _box(svg)
    assert x0 >= 12 and y0 >= 20 and x1 <= 388 and y1 <= 366, (x0, y0, x1, y1)


@pytest.mark.parametrize("form", FORMS, ids=IDS)
def test_a_garment_is_outlined_in_its_brands_ink(form):
    """A house style recolors the kit's ink outlines only (gen#849), so the cloth's pieces are
    outlined in ink and never in the cloth's own color."""
    look, marks = form
    style = next(s for s in house_styles.HOUSE_STYLES.values() if s.ink != kit.INK)
    params = {"look": look} | {k: v for k, v in marks.items() if v}
    svg = kit.render(SHAPES[look], kit.Fill("solid", BLUE), brand="x", style=style, params=params)
    pieces = re.findall(rf'<path [^>]*fill="{BLUE}"[^>]*>', svg)
    assert len(pieces) >= 3
    assert [p for p in pieces if f'stroke="{style.ink}"' not in p] == []


def test_a_cropped_top_is_short_and_a_tunic_is_long():
    """A garment keeps its proportions: none is stretched or squashed to fill the square."""
    bare = {"neckline": "crew", "sleeve": "sleeveless"}
    assert 1.2 <= _ratio("top", bare) <= 1.5
    assert 0.8 <= _ratio("top", bare | {"cut": "cropped"}) <= 1.0
    assert 1.1 <= _ratio("top", {"neckline": "v_neck", "cut": "camisole"}) <= 1.4
    assert (
        _ratio("top", {"cut": "cropped"})
        < 0.8
        < _ratio("top", {})
        < _ratio("top", {"cut": "tunic"}) + 0.1
    )
    hems = {c: _part_box("cardigan", {"cut": c}, "hem") for c in ("", "cropped", "longline")}
    assert hems["cropped"][3] < hems[""][3] - 40
    wide = {c: b[2] - b[0] for c, b in hems.items()}
    assert wide["longline"] < wide[""], "a longline body is narrower for its length"


def _part_box(look: str, marks: dict[str, str], part: str) -> tuple[float, float, float, float]:
    svg = _draw(look, marks)
    d = re.search(rf'<path d="([^"]*)"[^>]*class="part-{part}"', svg)
    assert d, (look, marks, part)
    lift = re.search(r'<g transform="translate\(0 (-?\d+)\)">', svg)
    x0, y0, x1, y1 = _box(f'<svg xmlns="http://www.w3.org/2000/svg"><path d="{d[1]}"/></svg>')
    dy = float(lift[1]) if lift else 0.0
    return x0, y0 + dy, x1, y1 + dy


@pytest.mark.parametrize(
    ("look", "marks", "part", "pieces"),
    [
        ("top", {"neckline": "crew"}, "collar", 1),
        ("top", {"neckline": "boat", "sleeve": "sleeveless"}, "collar", 1),
        ("top", {"sleeve": "long"}, "hem", 1),
        ("top", {"cut": "camisole", "neckline": "scoop"}, "hem", 1),
        ("tee", {}, "collar", 1),
        ("jumper", {"neckline": "roll_neck"}, "collar", 1),
        ("jumper", {}, "hem", 1),
        ("cardigan", {}, "collar", 1),
        ("cardigan", {}, "hem", 1),
        ("polo", {}, "collar", 2),
        ("polo", {}, "hem", 1),
        ("shirt", {}, "collar", 2),
        ("shirt", {}, "buttons", 6),
        ("shirt", {"pocket": "one"}, "pocket", 1),
        ("shirt", {}, "hem", 1),
        ("blouse", {}, "collar", 2),
        ("blouse", {}, "buttons", 7),
        ("blouse", {"pocket": "one"}, "pocket", 1),
        ("blouse", {}, "hem", 1),
    ],
)
def test_a_named_part_is_colored_on_the_garments_own_outline(look, marks, part, pieces):
    """A red collar follows the collar, with its ribs and its light over the color."""
    plain = re.findall(rf'<path d="([^"]*)"[^>]*class="part-{part}"', _draw(look, marks))
    red = _draw(look, marks, detail=(part, "#c8322b"))
    drawn = re.findall(rf'<path d="([^"]*)" fill="#c8322b"[^>]*data-part="{part}"', red)
    assert drawn == plain and len(drawn) == pieces


# --------------------------------------------------------------------------
# What is read from a record
# --------------------------------------------------------------------------


def _marks(ptype: str, title: str, neckline: str | None = None, **said: str) -> dict[str, str]:
    shape = {"Shirt": "blouse", "Blouse": "blouse", "Tee": "tshirt"}.get(ptype, "top")
    rec = {
        "product_type": ptype,
        "title": title,
        "drawing": {"shape": shape},
        "attributes": [{"key": k, "value": v} for k, v in said.items()],
    }
    try:
        return textured_looks.params(rec | ({"neckline": neckline} if neckline else {}))
    except (AttributeError, KeyError, TypeError) as error:
        return {"not read": repr(error)}


@pytest.mark.parametrize(
    ("ptype", "title", "neckline", "said", "marks"),
    [
        ("Tee", "Cotton Crew Neck Tee", None, {}, {"look": "tee"}),
        ("Tee", "Henley Tee", None, {}, {"look": "tee", "cut": "henley"}),
        ("Tee", "Kids' Ringer Tee", None, {}, {"look": "tee", "cut": "ringer"}),
        ("Tee", "Breton Stripe Tee", None, {}, {"look": "tee", "cloth": "breton"}),
        ("T-Shirt", "Blue Otter T-Shirt", "crew", {}, {"look": "tee"}),
        ("Top", "Petite Stretch Jersey Top", "crew", {}, {"look": "top", "cloth": "jersey"}),
        ("Top", "Womens Slash Neck Satin Top", "slash", {"fit": "Cropped"},
         {"look": "top", "cloth": "satin", "cut": "cropped", "neck": "slash"}),
        ("Top", "Womens Lace Trim Jersey Square Neck Camisole", "square", {"fit": "Relaxed"},
         {"look": "top", "cloth": "jersey", "cut": "camisole", "trim": "lace"}),
        ("Top", "Womens Viscose Collared Tunic", "collared", {"fit": "Regular"},
         {"look": "top", "cloth": "jersey", "cut": "tunic", "neck": "collared"}),
        ("Jumper", "Womens Lambswool Crew Neck Jumper", "crew",
         {"material": "Lambswool", "knit_style": "Crew Neck"}, {"look": "jumper", "cloth": "knit"}),
        ("Jumper", "Mens Cashmere Half Zip Jumper", "high",
         {"material": "Cashmere", "knit_style": "Half Zip"},
         {"look": "jumper", "cloth": "fine", "close": "half_zip"}),
        ("Jumper", "Mens Cotton Quarter Zip Jumper", "high",
         {"material": "Cotton", "knit_style": "Quarter Zip"},
         {"look": "jumper", "cloth": "fine", "close": "quarter_zip"}),
        ("Jumper", "Mens Cotton Cable Knit Jumper", "crew",
         {"material": "Cotton", "knit_style": "Cable Knit"}, {"look": "jumper", "cloth": "cable"}),
        ("Jumper", "Chunky Cable Knit Jumper", "crew", {}, {"look": "jumper", "cloth": "cable"}),
        ("Jumper", "Brown Polo Jumper", "collared", {},
         {"look": "jumper", "cloth": "knit", "neck": "collared"}),
        ("Knitted Top", "Womens Merino Wool Knitted Slipover", "v-neck",
         {"material": "Merino wool", "knit_style": "Slipover"},
         {"look": "jumper", "cloth": "fine"}),
        ("Cardigan", "Mens Wool Blend Shawl Collar Cardigan", "collared",
         {"material": "Wool blend", "knit_style": "Shawl Collar"},
         {"look": "cardigan", "cloth": "knit", "neck": "shawl"}),
        ("Cardigan", "Mens Cotton Zip Through Cardigan", "high",
         {"material": "Cotton", "knit_style": "Zip Through"},
         {"look": "cardigan", "cloth": "fine", "close": "zip"}),
        ("Cardigan", "Womens Cotton Cropped Cardigan", "crew",
         {"material": "Cotton", "knit_style": "Cropped"},
         {"look": "cardigan", "cloth": "fine", "cut": "cropped"}),
        ("Cardigan", "Womens Cotton Longline Cardigan", "v-neck",
         {"material": "Cotton", "knit_style": "Longline"},
         {"look": "cardigan", "cloth": "fine", "cut": "longline"}),
        ("Polo Shirt", "Mens Pique Cotton Regular Fit Tipped Polo Shirt", "collared", {},
         {"look": "polo", "cloth": "pique", "trim": "tipped"}),
        ("Polo Shirt", "Mens Linen Cotton Slim Fit Button Down Polo Shirt", "collared", {},
         {"look": "polo", "cloth": "slub", "trim": "buttoned"}),
        ("Shirt", "White Shirt", "collared", {}, {"look": "shirt", "cloth": "poplin"}),
        ("Shirt", "Mens Washed Oxford Button Down Collar Shirt", "collared",
         {"collar": "Button Down", "sleeve_length": "Long"},
         {"look": "shirt", "cloth": "oxford", "collar": "button_down", "pocket": "one"}),
        ("Shirt", "Band Collar Cotton Shirt", "collared", {},
         {"look": "shirt", "cloth": "poplin", "collar": "band"}),
        ("Shirt", "Wrenfield Without a Crease Short Sleeve Shirt", "collared", {},
         {"look": "shirt", "cloth": "poplin", "arm": "short"}),
        ("Shirt", "Mens Mid Weight Denim Shirt", "collared", {"sleeve_length": "Short"},
         {"look": "shirt", "cloth": "twill", "arm": "short", "pocket": "two"}),
        ("Shirt", "Mens Regular Fit Shirt", "collared", {"material": "Soft Flannel"},
         {"look": "shirt", "cloth": "flannel"}),
        ("Blouse", "Lantern Sleeve Blouse", "collared", {},
         {"look": "blouse", "cloth": "poplin", "arm": "lantern"}),
        ("Blouse", "Tie Neck Satin Blouse", "tie-neck", {},
         {"look": "blouse", "cloth": "satin", "collar": "bow"}),
        ("Blouse", "Pleated Crepe Blouse", "collared", {"sleeve_length": "Three quarter"},
         {"look": "blouse", "cloth": "crepe", "arm": "three_quarter", "front": "pleats"}),
        ("Blouse", "Blouse with Green Pocket", "collared", {},
         {"look": "blouse", "cloth": "poplin", "pocket": "one"}),
    ],
)  # fmt: skip
def test_the_marks_a_record_states_are_read(ptype, title, neckline, said, marks):
    assert _marks(ptype, title, neckline, **said) == marks


def test_a_look_of_another_kit_gets_no_marks_from_here():
    assert top_looks.params({"title": "Henley", "attributes": []}, "jersey") == {}


def test_the_looks_are_drawn_by_these_three_kits():
    tables = top_looks.tables()
    assert tables == (
        kit_textured_tops.DRAWINGS,
        kit_textured_knits.DRAWINGS,
        kit_textured_shirts.DRAWINGS,
    )
    assert {name for t in tables for name in t} == set(top_looks.LOOKS.values())
    assert set(top_looks.BOTTOMS) == set(top_looks.LOOKS.values())
    assert set(top_looks.BOTTOMS.values()) == {0.86}


@pytest.mark.parametrize(("base", "light"), [(NAVY, True), (CREAM, False)])
def test_a_seam_shows_on_a_dark_cloth_and_on_a_pale_one(base, light):
    cloth = tops_cloth.Cloth(base, kit.Fill("solid", base), "jersey")

    def tone(color: str) -> float:
        return sum(int(color[i : i + 2], 16) for i in (1, 3, 5)) / 3

    for thread in (cloth.thread, cloth.seam, cloth.trim):
        assert (tone(thread) > tone(base) + 40) if light else (tone(thread) < tone(base) - 40)
    edges = [p for p in cloth.piece("M0,0 L9,9 L0,9 Z") if 'stroke="#ffffff"' in p]
    assert len(edges) == light, "a dark garment has a fine light line along its edge"


if __name__ == "__main__":
    PINS.write_text(json.dumps(_pins(), indent=1) + "\n")
