"""A family of textured looks is a module, found by walking its package (#1653).

The tests plant a probe module in a throwaway directory put on the package path, then hold the
contract of :mod:`textured_look_families` on the modules that are there.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest

from synthetic_ecommerce_data.domains.retail import (
    export,
    scale,
    textured_look_families,
    textured_looks,
)
from synthetic_ecommerce_data.domains.retail.textured_look_families import (
    bedding,
    clothes_cakes,
    gifts,
    lights_figures,
    outfits,
    pouches,
    shoe_pairs,
    shoes,
    spirits_oils,
)

#: The families that were rows of ``textured_looks.py``: one product of each, and its look. A new
#: family needs no row here.
MOVED = (
    (bedding, "Throws", "draped_throw", "Knitted Throw", "draped"),
    (clothes_cakes, "Cake", "cake", "Birthday Cake", "iced"),
    (gifts, "Lipstick", "lipstick", "Lipstick", "satin"),
    (lights_figures, "Toy Vehicle", "car", "Racing Car", "racing car"),
    (outfits, "Belt", "belt", "Leather Belt", "coil"),
    (pouches, "Wash Bag", "pouch", "Waffle Wash Bag", "waffle"),
    (shoe_pairs, "Clogs", "shoe", "Clogs", "clog"),
    (shoes, "Brogues", "shoe", "Brogues", "leather"),
    (spirits_oils, "Gin", "bottle", "London Dry Gin", "gin"),
)

PROBE = """
LOOKS = {("Zz Ball", "zz_ball"): "zz-felt"}
KINDS = {"zz-felt": (("Spotted", "spots"),)}
BOTTOMS = {"zz-felt": 0.81}
PACK_BOTTOMS = {"zz-felt": 0.83}

def look(rec):
    return "zz-net" if rec["title"] == "Zz Net" else None

def params(rec):
    return {"seam": "red"} if rec["title"] == "Zz Net" else {}

def sku_params(rec, sku):
    return {"bounce": sku["bounce"]} if "bounce" in sku else {}

def tables():
    return ({"zz-felt": "the felt drawing", "zz-net": "the net drawing"},)
"""


def _families(monkeypatch, tmp_path: Path, name: str, text: str):
    """The package's families with a module ``name`` among them, which is forgotten afterwards."""
    (tmp_path / f"{name}.py").write_text(text, encoding="utf-8")
    path = [*textured_look_families.__path__, str(tmp_path)]
    monkeypatch.setattr(textured_look_families, "__path__", path)
    module = f"{textured_look_families.__name__}.{name}"
    monkeypatch.setitem(sys.modules, module, None)  # so the import below is undone too
    del sys.modules[module]
    return textured_look_families.families()


def _rec(ptype: str, shape: str, title: str) -> dict:
    return {"product_type": ptype, "title": title, "drawing": {"shape": shape}}


def _names(module) -> set[str]:
    return {look for table in module.tables() for look in table}


def test_the_shared_module_holds_no_row_of_its_own() -> None:
    """A row written there is a line every pull request on another look edits too."""
    source = textured_looks.__file__
    assert source is not None
    text = Path(source).read_text(encoding="utf-8")
    assert textured_looks.LOOKS and textured_looks.BOTTOMS
    assert [look for look in set(textured_looks.LOOKS.values()) if f'"{look}"' in text] == []
    # nor does it name a family or a kit: the package finds them
    imported = re.findall(r"^\s*from synthetic_ecommerce_data\S* import .*", text, re.MULTILINE)
    assert [line.split(" import ")[1] for line in imported] == ["textured_look_families"]


def test_a_family_is_drawn_with_no_shared_file_edited(monkeypatch, tmp_path: Path) -> None:
    families = _families(monkeypatch, tmp_path, "aa_probe", PROBE)
    assert families[0].__name__.endswith(".aa_probe")  # read in the order of the names
    assert len(families) == len(textured_looks.FAMILIES) + 1
    monkeypatch.setattr(textured_looks, "FAMILIES", families)
    for name, rows in (
        ("LOOKS", {("Zz Ball", "zz_ball"): "zz-felt"}),
        ("KINDS", {"zz-felt": (("Spotted", "spots"),)}),
        ("BOTTOMS", {"zz-felt": 0.81}),
        ("PACK_BOTTOMS", {"zz-felt": 0.83}),
    ):
        table = textured_look_families.merged(families, name)
        assert table == getattr(textured_looks, name) | rows, name
        monkeypatch.setattr(textured_looks, name, table)
    ball, net = _rec("Zz Ball", "zz_ball", "Spotted Ball"), _rec("Zz Net", "net", "Zz Net")
    assert textured_looks.look(ball) == "zz-felt"
    assert textured_looks.params(ball) == {"look": "zz-felt", "kind": "spots"}
    assert textured_looks.params(ball | {"title": "Ball"}) == {"look": "zz-felt"}
    assert textured_looks.look(net) == "zz-net"
    assert textured_looks.params(net) == {"look": "zz-net", "seam": "red"}
    assert textured_looks.drawing({"look": "zz-felt"}) == "the felt drawing"
    assert textured_looks.drawing({"look": "zz-net"}) == "the net drawing"
    assert textured_looks.look(_rec("Zz Other", "net", "Other")) is None
    assert textured_looks.params(_rec("Zz Other", "net", "Other")) == {}


def test_a_family_that_only_adds_params_is_asked_for_a_product_with_no_look(monkeypatch) -> None:
    cloth = SimpleNamespace(params=lambda rec: {"cloth": "wool"}, tables=lambda: ())
    monkeypatch.setattr(textured_looks, "FAMILIES", (cloth,))
    assert textured_looks.params(_rec("Zz Suit", "suit", "Suit")) == {"cloth": "wool"}


def test_what_a_family_shows_of_a_sku_reaches_its_image(monkeypatch) -> None:
    """``export.drawing_spec`` asks every family, so a family edits no line there either."""
    rec = next(r for r in scale.templates() if r["product_type"] == "T-Shirt")
    sku = rec["skus"][0]
    before = export.drawing_spec(rec, sku)
    assert textured_looks.sku_params(rec, sku) == {}
    one = SimpleNamespace(sku_params=lambda rec, sku: {"zz_sku": sku["sku"]})
    two = SimpleNamespace(sku_params=lambda rec, sku: {"zz_title": rec["title"]})
    monkeypatch.setattr(textured_looks, "FAMILIES", (*textured_looks.FAMILIES, one, two))
    added = {"zz_sku": sku["sku"], "zz_title": rec["title"]}
    assert textured_looks.sku_params(rec, sku) == added
    assert export.drawing_spec(rec, sku) == before | {"params": before["params"] | added}


@pytest.mark.parametrize(
    ("text", "said"),
    (
        ('LOOKS = {("Zz", "zz"): "zz"}\n', "zz_probe defines no tables()"),
        ("def tables():\n    return ()\n", "zz_probe defines none of LOOKS, look, params"),
    ),
    ids=("no-table", "picks-nothing"),
)
def test_a_module_the_drawing_would_skip_is_refused(monkeypatch, tmp_path, text, said) -> None:
    with pytest.raises(ValueError) as refused:
        _families(monkeypatch, tmp_path, "zz_probe", text)
    assert said in str(refused.value)


@pytest.mark.parametrize(
    ("name", "row", "owner"),
    (
        ("LOOKS", '{("Gin", "bottle"): "zz"}', "spirits_oils"),
        ("KINDS", '{"coil": ()}', "outfits"),
        ("BOTTOMS", '{"foam": 0.5}', "bedding"),
        ("PACK_BOTTOMS", '{"glass": 0.5}', "clothes_cakes"),
    ),
)
def test_a_row_two_families_claim_is_refused(monkeypatch, tmp_path, name, row, owner) -> None:
    text = f"{name} = {row}\ndef look(rec): ...\ndef tables(): return ()\n"
    families = _families(monkeypatch, tmp_path, "zz_twin", text)
    with pytest.raises(ValueError) as refused:
        textured_look_families.merged(families, name)
    assert f"families.zz_twin is also in {textured_look_families.__name__}.{owner}" in str(
        refused.value
    )


def test_a_twin_stops_the_import(tmp_path: Path) -> None:
    (tmp_path / "zz_twin.py").write_text(
        'LOOKS = {("Gin", "bottle"): "zz"}\ndef tables(): return ()\n', encoding="utf-8"
    )
    code = (
        "from synthetic_ecommerce_data.domains.retail import textured_look_families as families\n"
        f"families.__path__.append({str(tmp_path)!r})\n"
        "from synthetic_ecommerce_data.domains.retail import textured_looks\n"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert done.returncode != 0
    assert "LOOKS ('Gin', 'bottle') of" in done.stderr


def test_every_product_is_picked_by_one_family_at_most() -> None:
    """``LOOKS`` refuses two rows for one shape at import; a family that reads the title is only
    known to clash with another on the products themselves. Nor may two set the same param."""
    used: Counter[str] = Counter()
    clashes = []
    templates = scale.templates()
    assert templates, "no built template to pick"
    for rec in templates:
        category = (rec["product_type"], rec["drawing"]["shape"])
        picked, keys = [], Counter[str]()
        for family in textured_looks.FAMILIES:
            looks = [getattr(family, "LOOKS", {}).get(category)]
            looks += [family.look(rec)] if hasattr(family, "look") else []
            picked += [(family.__name__, look) for look in looks if look]
            keys.update(getattr(family, "params", lambda rec: {})(rec).keys())
        used.update(name for name, _ in picked)
        if len(picked) > 1 or any(count > 1 for count in keys.values()):
            clashes.append((category, rec["title"], picked, keys))
    picking = {
        f.__name__ for f in textured_looks.FAMILIES if hasattr(f, "LOOKS") or hasattr(f, "look")
    }
    assert picking and set(used) == picking, "a family that picks no product"
    assert clashes == []


@pytest.mark.parametrize(
    "family", textured_looks.FAMILIES, ids=lambda f: f.__name__.rpartition(".")[2]
)
def test_a_family_draws_every_look_it_names(family) -> None:
    drawn = _names(family)
    picks = hasattr(family, "LOOKS") or hasattr(family, "look")
    assert bool(drawn) == picks, "a family picks looks and has no drawing, or the reverse"
    named = set(getattr(family, "LOOKS", {}).values())
    for table in ("KINDS", "BOTTOMS", "PACK_BOTTOMS"):
        named |= set(getattr(family, table, {}))
    assert sorted(named - drawn) == []


@pytest.mark.parametrize(
    ("family", "ptype", "shape", "title", "look"), MOVED, ids=[row[-1] for row in MOVED]
)
def test_a_moved_family_picks_and_draws_its_own_product(family, ptype, shape, title, look) -> None:
    tables = family.tables()
    assert isinstance(tables, tuple) and len(tables) >= 1
    rec = _rec(ptype, shape, title)
    assert textured_looks.look(rec) == look
    assert look in _names(family)
    assert textured_looks.drawing({"look": look}) in [table.get(look) for table in tables]


def test_a_type_sold_as_a_pouch_has_no_pouch_look_in_another_shape() -> None:
    assert pouches.look(_rec("Wash Bag", "pouch", "Waffle Wash Bag")) == "waffle"
    assert pouches.look(_rec("Wash Bag", "tote", "Waffle Wash Bag")) is None


def test_a_pack_of_hangers_draws_each_of_them() -> None:
    pack = _rec("Hanger", "hanger", "Velvet Hangers, Pack of 10") | {"description": ""}
    shown = outfits.params(pack)
    assert shown is not None and list(shown) == ["nested"]
    assert outfits.params(_rec("Belt", "belt", "Leather Belt")) == {}


def test_the_looks_load_without_the_kit() -> None:
    """``kit`` imports this module, so a family that imports a kit as it loads makes a cycle."""
    code = (
        "import sys\n"
        "from synthetic_ecommerce_data.domains.retail import textured_looks\n"
        "print([m for m in sys.modules if m.rpartition('.')[2].startswith('kit')])\n"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert (done.returncode, done.stdout.strip()) == (0, "[]"), done.stderr
