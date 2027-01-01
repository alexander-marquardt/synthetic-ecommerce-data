"""Carrot Computer sells the cPhone, cPad and cBook beside an unchanged Grape Computer (#1376, slice 1),
and the cWatch, the cBuds and its own cases and chargers for the cPhone and cPad (slice 2).

The maintainer (2026-12-13): "what about carrot computer with a bit out of the carrot ... and the a
cPhone, cPad, different series of computer cPhone pro, cPhone XL, etc. ?" and "we'll have both carrot
computer and the previous grape computer". ``carrot`` is a grocery word (loose carrots, carrot cake,
baby food), so the brand is ambiguous with a food at once, without naming a real brand.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped.

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import (
    baseline_rank,
    build_preview,
    electronics_rows,
    phone_range_rows,
    real_brands,
    scale,
)
from synthetic_ecommerce_data.domains.retail import house_styles as hs

CARROT = "Carrot Computer"
GRAPE = "Grape Computer"
#: The issue's table, the devices: product type -> model lines.
LINES = {
    "Smartphone": {"cPhone", "cPhone Pro", "cPhone XL"},
    "Tablet": {"cPad", "cPad Pro"},
    "Laptop": {"cBook 13", "cBook 15"},
    "Smartwatch": {"cWatch", "cWatch XL"},
    "Earbuds": {"cBuds", "cBuds Sport"},
}
#: Carrot Computer's own accessories (slice 2, #724's pattern): each names the cPhone or cPad it fits.
ACCESSORY_TYPES = {"Phone Case", "Charger"}
#: Every line an accessory may name: the cPhones and the cPads.
FITS = LINES["Smartphone"] | LINES["Tablet"]
#: Grape Computer's rows before this change: product id -> (title, price). They stay as they are.
GRAPE_ROWS = {
    "BRD-ECS015": ("Grape Computer Clear Case for GrapePhone 16", 29),
    "BRD-ECS016": ("Grape Computer Clear Case for GrapePhone 15", 27),
    "BRD-ECS017": ("Grape Computer Wallet Case for GrapePhone 15 Pro", 49),
    "BRD-ECS018": ("Grape Computer Folio Case for GrapePad Air", 69),
    "BRD-ECS019": ("Grape Computer Folio Case for GrapePad Pro", 89),
    "BRD-EDK010": ("Grape Computer Cube Desktop Computer", 699.0),
    "BRD-EDK011": ("Grape Computer Vista 24 Desktop Computer", 1299.0),
    "BRD-EKB009": ("Grape Computer Pocket Keyboard for GrapePhone 16", 59),
    "BRD-EKB010": ("Grape Computer Slim Keyboard for GrapePad Pro", 129),
    "BRD-ELP012": ("Grape Computer Folio 13 Laptop", 1099.0),
    "BRD-ELP013": ("Grape Computer Folio Max 15 Laptop", 1899.0),
    "BRD-EPH001": ("GrapePhone 15 Smartphone", 799.0),
    "BRD-EPH002": ("GrapePhone 15 Plus Smartphone", 899.0),
    "BRD-EPH003": ("GrapePhone 15 Pro Smartphone", 999.0),
    "BRD-EPH004": ("GrapePhone 14 Smartphone", 649.0),
    "BRD-EPH005": ("GrapePhone 13 Smartphone", 549.0),
    "BRD-EPH006": ("GrapePhone SE Smartphone", 429.0),
    "BRD-EPH027": ("GrapePhone 16 Smartphone", 899.0),
    "BRD-ETB001": ("GrapePad Tablet", 349.0),
    "BRD-ETB002": ("GrapePad Air Tablet", 599.0),
    "BRD-ETB003": ("GrapePad Pro Tablet", 1099.0),
    "BRD-ETB004": ("GrapePad mini Tablet", 499.0),
}  # fmt: skip
#: Every phone case's and screen protector's title before this change, by product id
#: (``scale.templates()`` at c4fbb4a429): a case's id is its phone's place in the phone range's list.
ACCESSORY_IDS = Path(__file__).parent / "fixtures" / "accessory_ids_1376.json"
#: The grocery product types a ``carrot`` food row has in the build.
FOOD_TYPES = {"Fresh Vegetables", "Cake", "Baby Food", "Tinned Food"}


@pytest.fixture(scope="module")
def templates() -> list[dict]:
    return scale.templates()


@pytest.fixture(scope="module")
def carrot(templates: list[dict]) -> list[dict]:
    return [d for d in templates if d["brand"] == CARROT]


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


def _attrs(d: dict) -> dict[str, str]:
    return {a["key"]: str(a["value"]) for a in d["attributes"]}


def _text(d: dict) -> str:
    return " ".join([d["brand"], d["title"], d["description"], *(_attrs(d).values())])


def test_carrot_computer_sells_each_model_line_of_the_table(carrot: list[dict]) -> None:
    held: dict[str, set[str]] = {}
    for d in carrot:
        if d["product_type"] not in ACCESSORY_TYPES:
            held.setdefault(d["product_type"], set()).add(_attrs(d)["model_line"])
    assert held == LINES


def test_carrot_computer_sells_its_own_cases_and_chargers_naming_the_cphone_or_cpad(
    carrot: list[dict],
) -> None:
    own = [d for d in carrot if d["product_type"] in ACCESSORY_TYPES]
    assert {d["product_type"] for d in own} == ACCESSORY_TYPES
    for d in own:
        fits = _attrs(d)["compatible_with"]
        assert fits in FITS, d["title"]
        assert d["title"].startswith(f"{CARROT} ") and d["title"].endswith(f" for {fits}"), d[
            "title"
        ]
    assert {_attrs(d)["compatible_with"] for d in own} & LINES["Tablet"]
    assert {_attrs(d)["compatible_with"] for d in own} & LINES["Smartphone"]


def test_no_other_brand_sells_a_carrot_device(templates: list[dict]) -> None:
    """A derived style never copies a Carrot row under another brand (the smartwatches are derived):
    another brand names a Carrot line only as the device its accessory fits."""
    words = re.compile(r"\bc(?:Phone|Pad|Book|Watch|Buds)\b")
    for d in templates:
        if d["brand"] != CARROT and words.search(d["title"]):
            assert re.search(r" for c(?:Phone|Pad|Buds)\b", d["title"]), d["title"]


def test_a_carrot_device_runs_carrot_os_and_comes_in_carrot_orange(carrot: list[dict]) -> None:
    mobile = [d for d in carrot if d["product_type"] in {"Smartphone", "Tablet"}]
    assert {_attrs(d)["operating_system"] for d in mobile} == {"Carrot OS"}
    assert any("Orange" in {s["color"] for s in d["skus"]} for d in carrot)


def test_grape_computer_is_unchanged(templates: list[dict]) -> None:
    grape = {d["product_id"]: (d["title"], d["price"]) for d in templates if d["brand"] == GRAPE}
    assert grape == GRAPE_ROWS


def test_no_existing_case_or_protector_id_moves(templates: list[dict]) -> None:
    before = json.loads(ACCESSORY_IDS.read_text())
    now = {
        d["product_id"]: d["title"]
        for d in templates
        if d["product_id"][:7] in {"BRD-ECR", "BRD-ESR"}
    }
    assert {pid: now.get(pid) for pid in before} == before
    added = sorted(set(now) - set(before))
    assert {now[pid].split(" for ", 1)[1] for pid in added} == LINES["Smartphone"]
    assert len(added) == 18
    for prefix in ("BRD-ECR", "BRD-ESR"):
        old = max(pid for pid in before if pid.startswith(prefix))
        assert all(pid > old for pid in added if pid.startswith(prefix)), prefix


def test_the_phone_range_gives_way_to_other_brands_cases_and_not_to_carrots() -> None:
    def pair(r: electronics_rows.Row) -> tuple[str, str]:
        return next(v for k, _, v, *_ in r.attrs if k == "compatible_with"), dict(r.params)["style"]

    added = phone_range_rows.PHONE_CASES_NEW
    assert ("Cindrel", "Clear Case for cPhone Pro") in {(r.brand, r.title) for r in added}
    both = {("cPhone", "clear"), ("cPhone Pro", "wallet"), ("cPhone XL", "rugged")}
    assert both <= {pair(r) for r in electronics_rows.PHONE_CASES if r.brand == CARROT}
    assert both <= {pair(r) for r in added}
    others = {pair(r) for r in electronics_rows.PHONE_CASES if r.brand != CARROT}
    assert not others & {pair(r) for r in added}


def test_no_carrot_name_borrows_a_real_name_or_suffix(carrot: list[dict]) -> None:
    assert real_brands.check(carrot) == []
    for d in carrot:
        text = _text(d)
        assert not re.search(r"\bi[A-Z]|Mac|\bMax\b|\bPlus\b|\bAir\b|\bmini\b", text), text


def test_real_brands_check_passes_on_the_whole_build(ceiling: list[dict]) -> None:
    assert real_brands.check(ceiling) == []
    assert {CARROT, GRAPE} <= {d["brand"] for d in ceiling}


def test_carrot_computer_draws_a_bitten_carrot_no_other_brand_uses(carrot: list[dict]) -> None:
    style = hs.HOUSE_STYLES.get(CARROT)
    assert style is not None, "Carrot Computer has a house style"
    mark = style.mark
    assert mark == "bitten_carrot"
    assert [b for b, s in hs.HOUSE_STYLES.items() if s.mark == mark] == [CARROT]
    for ptype in (*LINES, *ACCESSORY_TYPES):
        doc = next(d for d in carrot if d["product_type"] == ptype)
        brand_layer = build_preview.drawing_svg(doc).split('<g class="brand">', 1)[1]
        assert 'class="mark"' in brand_layer, ptype


def test_carrot_meets_a_computer_brand_and_a_food(templates: list[dict]) -> None:
    hits = [
        d for d in templates if {"carrot", "carrots"} & set(re.findall(r"[a-z]+", _text(d).lower()))
    ]
    types = {d["product_type"] for d in hits}
    assert {"Smartphone", "Tablet", "Laptop"} <= types
    assert types & FOOD_TYPES == FOOD_TYPES


#: A camel-case word: a lower-case letter followed by an upper-case one (``cPhone``, ``GrapePad``).
CAMEL = re.compile(r"\b\w*[a-z][A-Z]\w*\b")


def _as_the_build_splits(text: str) -> str:
    """``text`` with each camel-case word followed by its parts, as the build indexes it: elastic/prism's
    ``split_words`` filter (``word_delimiter_graph`` with ``preserve_original``) keeps ``cPhone`` and
    adds ``c`` and ``Phone``. The local baseline's own tokens keep ``cPhone`` whole, so without this
    a Carrot phone meets ``carrot phone`` on ``carrot`` alone, and its place behind the phone mounts
    turns on how many Carrot titles the build holds (slice 2 added 13)."""
    return CAMEL.sub(lambda m: f"{m[0]} {re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', m[0])}", text)


@pytest.fixture(scope="module")
def index(ceiling: list[dict]) -> baseline_rank.Index:
    return baseline_rank.Index(
        [
            {
                **d,
                "title": _as_the_build_splits(d["title"]),
                "description": _as_the_build_splits(d.get("description", "")),
            }
            for d in ceiling
        ]
    )


def _top(index: baseline_rank.Index, query: str) -> list[dict]:
    """The baseline's top 12 by text score alone, over the words the build indexes: popularity is
    drawn from one seeded stream, so adding rows moves every later product's draw (#432)."""
    return baseline_rank.rank(index, query, 12, popular=False)


def test_carrot_phone_returns_carrot_computer_phones(index: baseline_rank.Index) -> None:
    top = _top(index, "carrot phone")
    assert len(top) == 12
    phones = [d["title"] for d in top if (d["brand"], d["product_type"]) == (CARROT, "Smartphone")]
    assert len(phones) >= 2, [d["title"] for d in top]


def test_carrot_cake_returns_food_and_no_computer(index: baseline_rank.Index) -> None:
    top = _top(index, "carrot cake")
    assert len(top) == 12
    assert {d["product_type"] for d in top} == {"Cake"}
    assert CARROT not in {d["brand"] for d in top}


def test_cphone_pro_case_returns_cases_for_the_cphone_pro(index: baseline_rank.Index) -> None:
    top = _top(index, "cphone pro case")
    assert len(top) == 12
    cases = [
        d
        for d in top
        if d["product_type"] == "Phone Case" and _attrs(d).get("compatible_with") == "cPhone Pro"
    ]
    assert len(cases) >= 3, [d["title"] for d in top]
    assert CARROT in {d["brand"] for d in cases}, [d["title"] for d in top]


def test_a_device_title_names_its_brand_unless_the_line_already_does() -> None:
    rows = electronics_rows.SMARTPHONES + electronics_rows.TABLETS + electronics_rows.LAPTOPS
    titles = {r.title for r in rows}
    assert {
        f"{CARROT} cPhone Smartphone",
        f"{CARROT} cPad Tablet",
        f"{CARROT} cBook 13 Laptop",
    } <= titles
    assert {"GrapePhone 15 Smartphone", "GrapePad Tablet"} <= titles
