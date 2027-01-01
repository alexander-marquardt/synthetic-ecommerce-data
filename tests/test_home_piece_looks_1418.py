"""The looks of a desk, a cushion and a changing mat (gen#1418), drawn without building the catalog.

``tests/test_home_pieces_fill_1418.py`` measures every SKU. Here each form, material, print and
fitting is drawn on its own and held by what it shows and by its digest
(``tests/data/home_piece_looks_1418.json``). After a wanted change to a drawing, look at the
pictures, then write the digests again:

    uv run python tests/test_home_piece_looks_1418.py
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import (
    home_piece_looks,
    kit,
    kit_changing_mats,
    kit_cushion_prints,
    kit_cushions,
    kit_desks,
    sheet_extent,
    textured_looks,
)

DIGESTS = Path(__file__).parent / "data" / "home_piece_looks_1418.json"
OAK, BROWN, WHITE, SILVER, GREEN = "#c9a06a", "#5e3b25", "#f2efe8", "#b9bcc0", "#3c8d4f"
SHAPES = {"built desk": "desk", "plump cushion": "cushion", "padded mat": "changing_mat"}


def _draw(look: str, color: str = GREEN, **params: str) -> str:
    fill = kit.Fill("solid", color, "#333333", "#f2d14b")
    return kit.render(SHAPES[look], fill, params={"look": look} | params)


def _sheet(look: str, color: str = GREEN, **params: str) -> str:
    """:func:`_draw`, or what broke it, so that a broken drawing fails its digest by name."""
    try:
        return _draw(look, color, **params)
    except Exception as broken:  # any error at all is the finding
        return f"<svg><!-- broken: {broken!r} --></svg>"


def _read(rec: dict) -> dict[str, str]:
    """What the looks table reads from ``rec``, or what broke it."""
    try:
        return textured_looks.params(rec)
    except Exception as broken:  # any error at all is the finding
        return {"broken": repr(broken)}


def _cases() -> dict[str, str]:
    """Every drawing held by its digest, by name."""
    desk, cushion, mat = SHAPES
    out = {}
    for outline in ("rectangular", "l_shaped"):
        for drawers in "01234":
            name = f"desk {outline} {drawers}"
            out[name] = _sheet(desk, OAK, outline=outline, drawers=drawers)
    for color in (BROWN, WHITE, SILVER):
        out[f"desk {color}"] = _sheet(desk, color)
    for legs in ("panel", "hairpin"):
        out[f"desk on {legs}"] = _sheet(desk, OAK, legs=legs, drawers="0")
    for width, drawers in (("90", "0"), ("150", "3"), ("180", "0"), ("180", "2")):
        out[f"desk {width} {drawers}"] = _sheet(desk, WHITE, width=width, drawers=drawers)
    for form in (*kit_cushions.FORMS, "bolster"):
        out[f"cushion {form}"] = _sheet(cushion, form=form)
    for fabric in kit_cushions.FABRICS:
        out[f"cushion {fabric}"] = _sheet(cushion, fabric=fabric)
    for motif in (*kit_cushion_prints.PICTURES, "check", "leaves", "Golf Ball"):
        out[f"cushion print {motif}"] = _sheet(cushion, motif=motif)
    out["cushion pale print"] = _sheet(cushion, WHITE, motif="Hose")
    out["cushion words"] = _sheet(cushion, WHITE, words="tool kit")
    out["cushion trim"] = _sheet(cushion, WHITE, trim="#2f6db5")
    for wipe in ("yes", "no"):
        for size in ("standard", "large"):
            out[f"mat {wipe} {size}"] = _sheet(mat, wipe_clean=wipe, size=size)
        out[f"mat {wipe} pockets"] = _sheet(mat, WHITE, wipe_clean=wipe, compartments="2")
    for fitting in ("handle", "pouch", "clips"):
        out[f"mat {fitting}"] = _sheet(mat, wipe_clean="no", fitting=fitting)
    out["mat raised"] = _sheet(mat, edges="raised")
    out["mat trim"] = _sheet(mat, trim="#c8322b")
    return out


def _digest(svg: str) -> str:
    return hashlib.sha256(svg.encode()).hexdigest()[:16]


def test_each_drawing_is_the_one_that_was_looked_at() -> None:
    held = json.loads(DIGESTS.read_text())
    drawn = {name: _digest(svg) for name, svg in _cases().items()}
    assert drawn == held
    assert len(set(held.values())) >= len(held) - 2, "two cases draw the same picture"


def test_every_drawing_stays_on_the_sheet() -> None:
    cases = _cases()
    assert len(cases) > 80
    assert [name for name, svg in cases.items() if sheet_extent.overrun(svg)] == []


def _box(svg: str, cls: str) -> tuple[float, float]:
    """The widest and the tallest board of class ``cls``."""
    found = re.findall(
        rf'class="{cls}" x="[\d.]+" y="[\d.]+" width="([\d.]+)" height="([\d.]+)"', svg
    )
    assert found, cls
    return max(float(w) for w, _ in found), max(float(h) for _, h in found)


@pytest.mark.parametrize(
    ("width", "height"), [("90", "78"), ("120", "75"), ("150", "72"), ("180", "75")]
)
def test_a_desk_is_as_wide_for_its_height_as_its_record_states(width: str, height: str) -> None:
    svg = _draw("built desk", OAK, width=width, height=height, drawers="0")
    wide, tall = _box(svg, "edge")[0], _box(svg, "leg")[1]
    assert wide / tall == pytest.approx(float(width) / (float(height) - kit_desks.TOP), rel=0.01)


def test_a_desks_color_says_what_it_is_made_of() -> None:
    timber, paint, metal = (_draw("built desk", c, drawers="2") for c in (OAK, WHITE, SILVER))
    assert 'class="grain"' in timber and 'class="brushed"' not in timber
    assert 'class="grain"' not in paint and 'class="brushed"' not in paint
    assert 'class="brushed"' in metal and 'class="grain"' not in metal


def test_a_desk_has_exactly_its_drawers_and_only_a_corner_desk_a_return() -> None:
    for outline in ("rectangular", "l_shaped"):
        for width in ("90", "180"):
            for drawers in ("0", "1", "2", "3", "4"):
                svg = _draw("built desk", outline=outline, width=width, drawers=drawers)
                assert svg.count('class="drawer"') == int(drawers)
                assert svg.count('class="return"') == (outline == "l_shaped")


def test_a_desk_or_a_cushion_refuses_what_it_cannot_draw() -> None:
    with pytest.raises(ValueError, match="unknown desk legs"):
        _draw("built desk", legs="trestle")
    with pytest.raises(ValueError, match="unknown cushion fabric"):
        _draw("plump cushion", fabric="tin")


def test_a_cushion_is_piped_in_its_trim_and_prints_its_words() -> None:
    assert re.search(r'class="piping"[^>]*>', _draw("plump cushion"))
    assert _draw("plump cushion", WHITE, trim="#2f6db5").count("#2f6db5") == 1
    assert "#2f6db5" not in _draw("plump cushion", WHITE)
    svg = _draw("plump cushion", WHITE, words="step ladder")
    assert ">STEP<" in svg and ">LADDER<" in svg


def test_a_mat_shows_its_cover_its_pockets_and_its_fitting() -> None:
    glossy = _draw("padded mat", compartments="2")
    assert 'class="sheen"' in glossy and 'class="quilt-stitch"' not in glossy
    assert glossy.count('class="compartment"') == 2
    quilted = _draw("padded mat", wipe_clean="no", fitting="handle", trim="#c8322b")
    assert 'class="quilt-stitch"' in quilted and 'class="sheen"' not in quilted
    assert 'class="handle"' in quilted and 'class="compartment"' not in quilted
    assert re.search(r'stroke="#c8322b"[^>]* class="binding"', quilted)
    assert 'class="pouch"' in _draw("padded mat", fitting="pouch")
    assert _draw("padded mat", fitting="clips").count('class="strap"') == 2


def test_raised_edges_stand_higher_than_plain_ones() -> None:
    assert kit_changing_mats._section(0.1, 92, 34) == pytest.approx(92)
    assert kit_changing_mats._section(0.5, 92, 34) == 34
    assert kit_changing_mats._section(0.0, 92, 34) == 0
    assert kit_changing_mats._section(0.9, 92, 34) == pytest.approx(92)


def _rec(ptype: str, shape: str, title: str, text: str = "", **stated: str) -> dict:
    return {
        "product_type": ptype,
        "title": title,
        "description": text,
        "drawing": {"shape": shape},
        "attributes": [{"key": k, "value": v} for k, v in stated.items()],
    }


def test_a_record_is_drawn_from_what_it_states() -> None:
    read = _read
    desk = _rec("Desk", "desk", "A Desk", item_width="120", item_height="75", item_depth="60")
    assert read(desk) == {"look": "built desk", "width": "120", "height": "75", "depth": "60"}
    assert read(_rec("Cushion", "cushion", "Kayak Print Cushion", fabric="Velvet")) == {
        "look": "plump cushion", "fabric": "velvet", "motif": "Kayak",
    }  # fmt: skip
    assert read(_rec("Cushion", "cushion", "Tent Stitch Cushion", fabric="Velvet")) == {
        "look": "plump cushion", "fabric": "needlepoint",
    }  # fmt: skip
    both = _rec("Cushion", "cushion", "A Cushion", fabric="Linen", material="Velvet")
    assert read(both) == {"look": "plump cushion", "fabric": "linen"}
    made = _rec("Cushion", "cushion", "A Cushion", material="Velvet")
    assert read(made) == {"look": "plump cushion", "fabric": "velvet"}
    said = "A cotton cushion printed with the words 'tool kit' and a joke."
    assert read(_rec("Cushion", "cushion", "Tool Kit Garage Cushion", said, material="Cotton")) == {
        "look": "plump cushion", "fabric": "cotton", "words": "tool kit",
    }  # fmt: skip
    assert read(_rec("Cushion", "cushion", "Oblong Cushion", material="Baby Face Fabric")) == {
        "look": "plump cushion", "form": "oblong", "fabric": "cotton",
    }  # fmt: skip


@pytest.mark.parametrize(
    ("title", "text", "own"),
    [
        ("A Mat", "A mat with raised edges.", {"edges": "raised"}),
        ("A Mat", "A quilted mat with a carry handle.", {"fitting": "handle"}),
        ("Mat with Waterproof Storage Pouch", "", {"fitting": "pouch"}),
        ("A Mat", "It clips onto a pram.", {"fitting": "clips"}),
        ("Red Trim Mat", "", {"trim": home_piece_looks.RED}),
    ],
)
def test_a_mats_fittings_are_read_from_its_record(title: str, text: str, own: dict) -> None:
    rec = _rec("Changing Mat", "changing_mat", title, text, mat_size="Large")
    assert _read(rec) == {"look": "padded mat", "size": "large"} | own


def test_every_form_and_print_a_title_can_name_is_drawn() -> None:
    assert {form for _, form in home_piece_looks.FORMS} <= {*kit_cushions.FORMS, "bolster"}
    drawn = {*kit_cushion_prints.PICTURES, "check", "leaves", "Golf Ball"}
    assert {motif for _, motif in home_piece_looks.PRINTS} == drawn


def test_another_type_keeps_the_shapes_own_drawing() -> None:
    for shape in SHAPES.values():
        assert textured_looks.params(_rec("Soft Toy", shape, "A Kayak Print Toy")) == {}
        assert home_piece_looks.params(_rec("Soft Toy", shape, "A Kayak Print Toy")) == {}


if __name__ == "__main__":
    DIGESTS.write_text(json.dumps({k: _digest(v) for k, v in _cases().items()}, indent=1) + "\n")
