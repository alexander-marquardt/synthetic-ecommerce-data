"""``docs/traps.md`` lists every kind of trap the generator sets (gen#1622).

No test here builds a release: the page's counts are a dated record, and the kinds, the rows and
the links are read from the code. The counting itself is held on a few products written out here.
"""

from __future__ import annotations

import importlib
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from synthetic_ecommerce_data import trap_registers, trap_rows, traps
from synthetic_ecommerce_data.core.model import Attribute, Catalog, ProductLine, Sku
from synthetic_ecommerce_data.domains import retail

#: A kind read from tables may move this far from its measured count before the page is measured
#: again, and no small kind is refused for a handful of products.
DRIFT, FEW = 0.25, 25


def test_every_kind_the_generator_registers_has_a_row():
    """Claim: a decoy class, a noise kind or a defect that no row covers fails here."""
    assert traps.missing_rows() == []


@pytest.mark.parametrize("new", ["decoy_rows:99", "noise:rumor", "stats:price in two currencies"])
def test_a_new_kind_with_no_row_is_named(new):
    assert traps.missing_rows([*trap_registers.registers(), new]) == [new]


def test_every_register_is_covered_once_and_still_exists():
    named = [c for t in trap_rows.TRAPS for c in t.covers] + list(trap_rows.NOT_TRAPS)
    assert sorted(named) == sorted(trap_registers.registers())


def test_every_module_that_names_its_decoys_is_read():
    """Claim: a retail module that lists decoy ids no register reads fails here."""
    known = frozenset().union(*trap_registers.authored().values())
    folder = Path(retail.__path__[0])
    naming = [f.stem for f in sorted(folder.glob("*.py")) if "\ndef decoy_ids(" in f.read_text()]
    assert len(naming) >= 8, naming
    for name in naming:
        ids = importlib.import_module(f"{retail.__name__}.{name}").decoy_ids()
        assert ids <= known, (name, sorted(ids - known)[:5])


def test_the_names_of_the_ordinary_brands_are_brands():
    counted = trap_registers._BRANDS
    assert all(counted.values()) and all(trap_registers._LINES.values())
    assert sum(map(len, counted.values())) == len(frozenset().union(*counted.values()))


# --- the page -------------------------------------------------------------------------------


def test_the_page_is_what_the_rows_and_the_counts_write():
    """Fix: ``uv run python -m synthetic_ecommerce_data.traps --write``."""
    text = traps.PAGE.read_text()
    assert traps.page(text, traps.committed()) == text


def test_the_page_lists_the_query_groups():
    text = traps.PAGE.read_text()
    missing = [g for g, q in trap_rows.QUERY_GROUPS.items() if f"| {g} | `{q}` |\n" not in text]
    assert missing == []


@pytest.mark.parametrize("trap", trap_rows.TRAPS, ids=lambda t: traps.slug(t.name))
def test_a_row_is_whole(trap):
    """Claim: products carry it, its links open, its groups exist, and it names a source or none."""
    n = traps.committed()["traps"][traps.slug(trap.name)]
    assert n["skus"] >= n["retail"] + n["industrial"] > 0
    assert trap.hurts and set(trap.hurts) <= set(trap_rows.QUERY_GROUPS)
    assert trap.shops == trap_rows.NONE or "https://" in trap.shops
    assert trap.docs, trap.name
    for doc in trap.docs:
        file, _, anchor = doc.partition("#")
        path = (traps.PAGE.parent / file).resolve()
        assert path.is_file(), doc
        headings = re.findall(r"^#+ (.+)$", path.read_text(), re.MULTILINE)
        assert not anchor or anchor in map(traps.slug, headings), doc


def test_the_rows_and_the_counts_name_the_same_kinds():
    names = [traps.slug(t.name) for t in trap_rows.TRAPS]
    assert len(set(names)) == len(names)
    assert set(traps.committed()["traps"]) == set(names)
    assert {t.section for t in trap_rows.TRAPS} == set(range(len(trap_rows.SECTIONS)))


def test_the_counts_are_near_the_tables_of_today():
    """Claim: a kind read from tables alone still has about the products the page says.

    Fix: ``uv run python -m synthetic_ecommerce_data.traps --measure`` (about five minutes)."""
    tables, counted = trap_registers.authored(), traps.committed()["traps"]
    whole = [t for t in trap_rows.TRAPS if set(t.covers) <= set(tables)]
    assert len(whole) >= 15, "the kinds that are read from tables"
    for trap in whole:
        now = len(frozenset().union(*(tables[c] for c in trap.covers)))
        was = counted[traps.slug(trap.name)]["retail"]
        assert abs(now - was) <= max(FEW, DRIFT * was), (trap.name, was, now)


# --- counting -------------------------------------------------------------------------------


def _doc(product_id="X", title="Plain Mug", **more) -> dict:
    return {
        "product_id": product_id, "title": title, "brand": "Nobody", "department": ["Home"],
        "product_type": "Mug", "category_path": ["Home", "Mugs"], "attributes": [],
        "skus": [{"sku": f"{product_id}-1", "color": "Blue"}, {"sku": f"{product_id}-2"}], **more,
    }  # fmt: skip


def _attr(key: str, value: str) -> dict:
    return {"key": key, "name": key, "value": value}


@pytest.mark.parametrize(
    ("record", "register"),
    [
        (_doc("PLT-DXS01"), "decoy_rows:1"),
        (_doc(brand="Cotton"), "brand:ordinary"),
        (_doc(brand="Lucky Lemons"), "brand:fruit"),
        (_doc(title="Nobody Red Cask Whisky"), "line:color"),
        (_doc(title="Nobody No Hammer Needed Glue"), "line:without"),
        (_doc(attributes=[_attr("scent", "Lemon")]), "collision_words"),
        (_doc(title="Garden Party", product_type="Video Game"), "video_game:titles"),
        (_doc(attributes=[_attr("compatible_with", "GrapePhone 15")]), "compatible_with"),
        (_doc(product_type="Foundation"), "color:shade-code"),
        (_doc(category_path=["Home", "Thin"]), "category:thin"),
        (_doc(product_type="Range Cooker"), "clash:range"),
    ],
)
def test_a_retail_product_is_marked_on_every_sku(record, register):
    marks = trap_registers.retail_marks(record, frozenset({("Home", "Thin")}))
    assert marks == {register: {s["sku"] for s in record["skus"]}}


def test_a_plain_retail_product_carries_nothing():
    assert trap_registers.retail_marks(_doc()) == {}
    assert trap_registers.retail_marks(_doc(title="Garden Party Mug")) == {}
    assert trap_registers.retail_marks(_doc(title="Nobody", product_type="Video Game")) == {}


def test_a_near_white_shade_marks_its_own_sku():
    record = _doc(skus=[{"sku": "a", "color": "Ivory"}, {"sku": "b", "color": "White"}])
    assert trap_registers.retail_marks(record) == {"color:near-white": {"a"}}


def _sku(sku: str, title: str, *pairs: tuple[str, str, float | None], **more) -> Sku:
    attributes = tuple(Attribute(name=n, value=v, value_num=x) for n, v, x in pairs)
    return Sku(
        sku=sku, title=title, description="", attributes=attributes, price_usd=1.0, stock=1,
        image_id=sku, **more,
    )  # fmt: skip


def _line(*children: Sku, type_key="end_mill", brand="Nobody") -> ProductLine:
    return ProductLine(
        product_id="P", type_key=type_key, title="T", brand=brand, series="S", category=("C",),
        attributes=(), children=children, dimension_provenance="", spec_quality="realistic",
        image_id="i",
    )  # fmt: skip


HALF, INCH = ("Milling Dia.", '1/2"', 0.5), ("Overall Length", '1"', 1.0)


@pytest.mark.parametrize(
    ("child", "register"),
    [
        (_sku("a", "N Ball Pein Hammer: Hickory Creek"), "hammers:4"),
        (_sku("a", "N Claw Series Ball Pein Hammer"), "hammers:0"),
        (_sku("a", "N Hickory-Look Claw Hammer"), "hammers:2"),
        (_sku("a", "T", noise="Not for M10 or M16 threads."), "noise:negative"),
        (_sku("a", "T", noise='Will not fit 1/4" sockets.'), "noise:negative"),
        (_sku("a", "T", noise='Also available in 1/4" sizes.'), "noise:also_available"),
        (_sku("a", "T", noise='12mm (approx. 15/32").'), "noise:unit_equivalent"),
        (_sku("a", "T", noise="Pair with M6x1 hex nuts."), "noise:fit_or_pairing"),
        (_sku("a", "T", noise="Brass (not steel)."), "noise:material_contrast"),
        (_sku("a", "T", noise="Suitable for aluminum."), "noise:work_material"),
        (_sku("a", "T", noise="Higher strength than Class 8.8."), "noise:standards"),
        (_sku("a", "T", noise="For use with socket cap screws."), "noise:application"),
        (_sku("a", "T", ("Thread Size", "M12x1.5", None)), "near_miss_thread"),
        (_sku("a", "T", ("Thread Size", "1/4-28", None)), "near_miss_thread"),
        (_sku("a", "T", ("Length", "3/8 in", 0.375)), "feed_style"),
        (_sku("a", "T", ("Length", "3/8 in.", 0.375)), "feed_style"),
        (_sku("a", 'N Mill: 1/2" Dia, 1" OAL', HALF, INCH), "title:two-sizes"),
        (_sku("a", "T", HALF, ("Shank Dia.", '0.5"', 0.5)), "stats:shank == cutting diameter"),
        (_sku("a", "T", HALF, ("Bore", "9mm", 0.354)), "stats:unit mixing within one record"),
    ],
)
def test_an_industrial_sku_is_marked(child, register):
    assert trap_registers.industrial_marks(_line(child), {}) == {register: {"a"}}


def test_a_plain_industrial_product_carries_nothing():
    child = _sku("a", 'N Mill: 1/2" Dia', HALF, INCH, ("Shank Dia.", '1/4"', 0.25))
    assert trap_registers.industrial_marks(_line(child), {}) == {}


def test_a_cross_reference_is_marked_by_its_kind():
    child = _sku("a", "T", compatibility="For M12 socket head cap screws (ISO 4762).")
    marks = trap_registers.industrial_marks(_line(child, type_key="hex_key"), {})
    assert marks == {"compat:hex_key": {"a"}}


def test_a_size_the_title_leaves_out_is_marked_on_that_sku():
    one = _sku("a", 'N Mill: 1/2" Dia', HALF)
    two = _sku("b", "N Mill", ("Milling Dia.", '3/4"', 0.75))
    assert trap_registers.industrial_marks(_line(one, two), {}) == {"title:no-size": {"b"}}


@pytest.mark.parametrize(
    ("more", "register"),
    [
        ({"type_key": "kit_assortment"}, "kits"),
        ({"type_key": "nut_splitters"}, "seed_decoys"),
        ({"type_key": "washer_flat"}, "clash:washer"),
        ({"brand": "Iron Heron"}, "brand:ordinary"),
    ],
)
def test_an_industrial_product_is_marked_on_every_sku(more, register):
    line = _line(_sku("a", "T"), _sku("b", "T"), **more)
    assert trap_registers.industrial_marks(line, {}) == {register: {"a", "b"}}


def test_a_change_to_the_published_record_is_marked():
    line = _line(_sku("a", "T"), _sku("b", "T"))
    assert trap_registers.industrial_marks(line, {"b": {"dropped"}}) == {"change:dropped": {"b"}}


@pytest.mark.parametrize(
    ("cls", "query", "title", "brand", "policy", "register"),
    [
        (1, "red case", "Case with Red Trim", "N", "color", "type_spec:1"),
        (4, "red mask", "Blue Mask, Red Ribbon", "N", "vocabulary", "type_spec:4:color"),
        (4, "silk scarf", "Satin Scarf", "N", "material", "type_spec:4"),
        (4, "red mask", "Blue Mask", "N", "vocabulary", "type_spec:4"),
        (7, "white tops", "Womens Knit Top", "White Heron", "generic", "type_spec:7"),
        (7, "dewy spray", "Matte Spray", "N", "generic", "type_spec:7:text"),
        (7, "ostrel mats", "Mats for Ostrel Seats", "N", "brand facet", "type_spec:7:maker"),
    ],
)
def test_a_spec_decoy_goes_to_the_kind_it_is(cls, query, title, brand, policy, register):
    row = SimpleNamespace(title=title, brand=brand)
    decoy = SimpleNamespace(cls=cls, query=query, policy=policy, row=row)
    assert trap_registers.spec_register(decoy) == register  # type: ignore[arg-type]


def _build() -> tuple[list[dict], Catalog]:
    """Ten plain mugs that share a category, one trap in it, and one industrial line."""
    mugs = [_doc(f"X{i}") for i in range(traps.trap_registers.THIN - 1)]
    both = _doc("PLT-DXS01", title="Nobody Red Cask Whisky", brand="Cotton")
    made = (Attribute(name="Milling Dia.", value='1/2"', value_num=0.5),)
    child = _sku("a", "N Mill", made=made)
    return [*mugs, both], Catalog((_line(child, brand="Iron Heron"),), {})


def test_products_and_skus_are_counted_once_per_kind():
    counts = traps.count(*_build())
    held = {name: tuple(n.values()) for name, n in counts["traps"].items() if any(n.values())}
    assert held == {
        "a-color-that-belongs-to-a-part": (1, 0, 2),
        "a-brand-that-holds-a-color-or-product-word": (1, 1, 3),
        "a-product-line-with-a-color-in-its-name": (1, 0, 2),
        "an-attribute-that-is-left-out": (0, 1, 1),
    }
    assert counts["products"] == {"retail": 10, "industrial": 1}
    assert counts["skus"] == {"retail": 20, "industrial": 1}
    assert counts["carrying"] == {"retail": 1, "industrial": 1}


def test_a_category_below_the_floor_is_thin():
    mugs, catalog = _build()
    thin = traps.count(mugs[1:], catalog)["traps"]["a-category-with-very-few-products"]
    assert thin == {"retail": 9, "industrial": 0, "skus": 18}


def test_the_command_writes_the_page_and_measures_only_when_asked(tmp_path, monkeypatch):
    page, counts = tmp_path / "traps.md", tmp_path / "counts.json"
    page.write_text(f"before\n{traps.BEGIN}\nSTALE\n{traps.END}\nafter\n")
    counts.write_text(traps.COUNTS.read_text())
    monkeypatch.setattr(traps, "PAGE", page)
    monkeypatch.setattr(traps, "COUNTS", counts)
    new = {**traps.committed(), "commit": "abc"}
    asked = []

    def measuring() -> dict:
        asked.append(1)
        return new

    assert traps.main([], measuring) == 0
    assert "STALE" in page.read_text()
    assert traps.main(["--write"], measuring) == 0
    text = page.read_text()
    assert text.startswith(f"before\n{traps.BEGIN}\nCounted on ") and "STALE" not in text
    assert text.endswith(f"\n{traps.END}\nafter\n") and not asked
    assert traps.main(["--measure"], measuring) == 0
    assert asked == [1] and counts.read_text() == json.dumps(new, indent=2) + "\n"
    assert "at commit `abc`" in page.read_text()


def test_a_measurement_states_its_day_and_its_commit_of_main(monkeypatch):
    asked = []

    def run(command, **options) -> SimpleNamespace:
        asked.append((command, options))
        return SimpleNamespace(stdout="0123456789abcdef\n")

    monkeypatch.setattr(traps.subprocess, "run", run)
    measured = traps.measure(_build)
    options = {"cwd": traps.ROOT, "capture_output": True, "text": True, "check": True}
    assert asked == [(["git", "merge-base", "HEAD", "origin/main"], options)]
    assert re.fullmatch(r"\d{4}-\d\d-\d\d", measured.pop("measured"))
    assert measured.pop("commit") == "012345678"
    assert measured == traps.count(*_build())


def test_the_counts_are_made_on_the_release_sizes(monkeypatch):
    mugs, catalog = _build()
    lines = []

    def generate(config) -> Catalog:
        lines.append(config.lines)
        return catalog

    monkeypatch.setattr(traps, "ceiling", lambda: SimpleNamespace(records=tuple(mugs)))
    monkeypatch.setattr(traps, "generate", generate)
    assert traps.release_builds() == (mugs, catalog)
    assert lines == [traps.LARGE_BUILD_LINES]
