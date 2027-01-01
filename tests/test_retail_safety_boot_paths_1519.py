"""Safety boots sit in the retail boots section and the industrial safety section (gen#1519).

A safety boot sat under ``Mens > Shoes > Boots > Safety boots`` only, so a shopper who browsed the
industrial ``Workshop & safety > Safety`` tree never met one, and the demo had no retail and
industrial product filed twice. Every safety boot, the men's and the new women's, is now one
document filed at its retail path and at ``Workshop & safety > Safety > Foot protection > Safety
boots`` through ``category_paths`` (gen#602, the mugs). The decoy safety boots of
:mod:`decoy_apparel` are safety boots, so they are filed at both too. The only other retail
products under ``Workshop & safety`` are the leather gardening gloves (gen#1521) and the racket
sports glasses rated for work (gen#1520).
"""

from __future__ import annotations

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.core import departments, letter_case, standard
from synthetic_ecommerce_data.domains.retail import export, multi_path, scale, scale_text
from synthetic_ecommerce_data.domains.retail import footwear_rows as fw
from synthetic_ecommerce_data.prism import index

ROOTS = ("Mens", "Womens")
#: The published paths, sentence case (the build records spell them in Title Case).
RETAIL = {root: (root, "Shoes", "Boots", "Safety boots") for root in ROOTS}
FOOT = ("Workshop & safety", "Safety", "Foot protection", "Safety boots")
#: Where a leather gardening glove is also filed (gen#1521).
WORK_GLOVES = ("Workshop & safety", "Safety", "Hand protection", "Work gloves")
#: Where a racket sports pair rated for work is also filed (gen#1520).
PROTECTIVE_GLASSES = ("Workshop & safety", "Safety", "Eye protection", "Protective glasses")
SEP = index.PATH_SEPARATOR
#: The men's safety boot SKUs on the ceiling build before this change (main 941c3fe3).
MENS_SKUS_BEFORE = 584
#: The women's range the issue asks for: about 100 SKUs.
WOMENS_SKUS = (80, 140)


@pytest.fixture(scope="module")
def documents() -> list[dict]:
    return scale.documents(ceiling_build())


@pytest.fixture(scope="module")
def boots(documents: list[dict]) -> dict[str, list[dict]]:
    """Every shipped safety boot, by root: decoys and derived styles too."""
    out: dict[str, list[dict]] = {root: [] for root in ROOTS}
    for d in documents:
        if tuple(d["category_path"]) in RETAIL.values():
            out[d["category_path"][0]].append(d)
    return out


def _filed(doc: dict) -> list[tuple[str, ...]]:
    return [tuple(p) for p in doc.get("category_paths", [doc["category_path"]])]


def _skus(docs: list[dict]) -> int:
    return sum(len(d["variants"]) for d in docs)


# --- the rule, on a build record -----------------------------------------------------------------


@pytest.mark.parametrize("root", ROOTS)
def test_other_paths_files_a_safety_boot_under_foot_protection(root: str) -> None:
    rec = {"product_id": "FTW-X", "category_path": [root, "Shoes", "Boots", "Safety Boots"]}
    assert multi_path.other_paths(rec) == [multi_path.FOOT_PROTECTION]


@pytest.mark.parametrize(
    "path",
    [("Mens", "Shoes", "Boots", "Walking Boots"), ("Kids", "Shoes", "Wellies"),
     multi_path.FOOT_PROTECTION],
    ids=["walking-boot", "kids-welly", "the-industrial-path-itself"],
)  # fmt: skip
def test_other_paths_files_nothing_else_under_foot_protection(path: tuple[str, ...]) -> None:
    rec = {"product_id": "FTW-X", "category_path": list(path), "skus": []}
    assert multi_path.FOOT_PROTECTION not in multi_path.other_paths(rec)


@pytest.mark.parametrize(
    ("product_type", "varies"), [("Safety Boots", False), ("Work Boots", True)]
)
def test_a_derived_safety_boot_keeps_its_toe_cap(product_type: str, varies: bool) -> None:
    """With two toe caps in the leaf's pool, a derived safety boot still keeps its own: the toe
    cap is also its toe_cap and midsole facts, which a re-draw of ``toe`` would not follow."""
    rec = {"category_path": ["Mens", "Shoes", "Boots"], "category_leaf": "Boots",
           "product_type": product_type, "title": "Leather Lace-Up Boots", "description": "",
           "attributes": [{"key": "toe", "value": "Steel Toe Cap"}]}  # fmt: skip
    two_caps: tuple[str, ...] = ("Steel Toe Cap", "Composite Toe Cap")
    pools = {("Boots", "toe"): two_caps}
    assert ("toe" in scale_text.variable_keys(rec, pools)) is varies


def test_the_foot_protection_path_is_under_an_industrial_department() -> None:
    assert letter_case.sentence_case(multi_path.FOOT_PROTECTION[0]) in departments.INDUSTRIAL


def test_the_authored_styles_hold_a_womens_safety_boot() -> None:
    womens = [
        d for d in fw.docs()
        if d["category_path"][0] == "Womens" and d["product_type"] == "Safety Boots"
    ]  # fmt: skip
    assert len(womens) >= 1
    for d in womens:
        assert d["category_path"] == ["Womens", "Shoes", "Boots", "Safety Boots"], d["product_id"]
        assert d["drawing"]["params"]["kind"] == "safety_boot", d["product_id"]


def test_an_authored_safety_boot_document_carries_both_paths() -> None:
    recs = [r for r in fw.docs() if r["product_type"] == "Safety Boots"]
    assert recs
    for rec in recs:
        doc = export.standard_document(rec)
        assert _filed(doc) == [RETAIL[rec["category_path"][0]], FOOT], rec["product_id"]
        assert standard.check_document(doc) == [], rec["product_id"]


# --- the ceiling build ---------------------------------------------------------------------------


def test_the_mens_range_does_not_move(boots: dict[str, list[dict]]) -> None:
    """The women's style is no decoy's exemplar and no template (``decoy_apparel.NOT_EXEMPLARS``),
    and a derived men's boot keeps its steel toe."""
    assert _skus(boots["Mens"]) == MENS_SKUS_BEFORE
    assert [d["title"] for d in boots["Mens"] if "Composite" in d["title"]] == []


def test_the_womens_range_is_about_a_hundred_skus(boots: dict[str, list[dict]]) -> None:
    lo, hi = WOMENS_SKUS
    assert lo <= _skus(boots["Womens"]) <= hi


@pytest.mark.parametrize("root", ROOTS)
def test_every_safety_boot_is_filed_at_both_paths(boots: dict[str, list[dict]], root: str) -> None:
    assert boots[root]
    bad = {d["product_id"]: _filed(d) for d in boots[root] if _filed(d) != [RETAIL[root], FOOT]}
    assert bad == {}, f"safety boots not filed at both paths: {sorted(bad)[:5]}"


def test_the_decoy_safety_boots_are_filed_at_both_paths(boots: dict[str, list[dict]]) -> None:
    decoys = [d for d in boots["Mens"] if d["product_id"].startswith("PLT-")]
    assert decoys
    assert [d["product_id"] for d in decoys if FOOT not in _filed(d)] == []


def test_the_foot_protection_node_holds_the_safety_boots_alone(
    documents: list[dict], boots: dict[str, list[dict]]
) -> None:
    """A filter on the industrial node finds every safety boot and nothing else, so beside the
    retail node it adds no further products (the facet's "adds no additional products")."""
    foot = SEP.join(FOOT)
    held = {
        d["product_id"]
        for d in documents
        if foot in index.project(d)[index.CATEGORY_PATH_FIELD]
    }  # fmt: skip
    assert held
    assert held == {d["product_id"] for root in ROOTS for d in boots[root]}


def test_only_boots_gloves_and_glasses_sit_under_an_industrial_department(
    documents: list[dict],
) -> None:
    under = {
        tuple(p) for d in documents for p in d.get("category_paths", [])
        if p[0] in departments.INDUSTRIAL
    }  # fmt: skip
    assert under == {FOOT, WORK_GLOVES, PROTECTIVE_GLASSES}


def test_a_safety_boot_is_searchable_by_both_of_its_paths(boots: dict[str, list[dict]]) -> None:
    rows = [
        row for root in ROOTS for d in boots[root]
        for row in standard.flat_documents(d, export.NUMERIC_FACTS)
    ]  # fmt: skip
    assert rows
    assert [row["sku"] for row in rows if "Foot protection" not in row["text"]] == []
    assert [row["sku"] for row in rows if "Boots" not in row["text"]] == []
