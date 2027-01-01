"""Prescription and reading glasses under Eyewear > Glasses (gen#1520, slice 3).

The Eyewear section held only further paths: every pair kept its own department. These are the
first glasses whose primary path is Eyewear, about 150 SKUs each at the ceiling build (the issue
counts what a search lists, one SKU per document). Both are drawn by ``spectacles`` in the textured
style of gen#1559: every SKU has a highlight and a shadow and fills half the product area.
"""

from __future__ import annotations

import functools
import sys
from collections import Counter
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.core import standard
from synthetic_ecommerce_data.domains.retail import (
    image_release,
    kit,
    real_classes,
    scale,
    type_registry,
)

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

PRESCRIPTION = ("Eyewear", "Glasses", "Prescription glasses")
READING = ("Eyewear", "Glasses", "Reading glasses")
FLOOR = 0.50
STRENGTHS = ["+1.00", "+1.50", "+2.00", "+2.50", "+3.00"]
#: Product type -> the SKUs its built templates hold at least, so an emptied type cannot pass.
FEWEST = {"Prescription Glasses": 18, "Reading Glasses": 40}
#: Every lens shape ``spectacles`` draws, each its own outline.
FRAMES = ["round", "oval", "square", "rectangle", "cat-eye", "browline"]


@pytest.fixture(scope="module")
def documents() -> list[dict]:
    return scale.documents(ceiling_build())


def _at(documents: list[dict], path: tuple[str, ...]) -> list[dict]:
    return [d for d in documents if tuple(d["category_path"]) == path]


@functools.cache
def _templates(ptype: str) -> list[dict]:
    return [r for r in scale.templates() if r["product_type"] == ptype]


@pytest.mark.parametrize("path", [PRESCRIPTION, READING], ids=lambda p: p[-1])
def test_each_node_holds_about_150_skus(documents: list[dict], path: tuple[str, ...]) -> None:
    docs = _at(documents, path)
    skus = sum(len(d["variants"]) for d in docs)
    assert len(docs) >= 15, len(docs)
    assert 120 <= skus <= 220, (len(docs), skus)


@pytest.mark.parametrize("path", [PRESCRIPTION, READING], ids=lambda p: p[-1])
def test_the_glasses_pass_the_standard_and_the_tree_rules(
    documents: list[dict], path: tuple[str, ...]
) -> None:
    docs = _at(documents, path)
    assert docs
    assert [e for d in docs for e in standard.check_document(d)] == []
    assert real_classes.check_category_paths(docs) == []


@pytest.mark.parametrize("path", [PRESCRIPTION, READING], ids=lambda p: p[-1])
def test_the_glasses_sit_at_one_path(documents: list[dict], path: tuple[str, ...]) -> None:
    docs = _at(documents, path)
    assert docs
    assert [d["product_id"] for d in docs if "category_paths" in d] == []


def test_every_reading_pair_comes_in_five_strengths(documents: list[dict]) -> None:
    docs = _at(documents, READING)
    assert docs
    for doc in docs:
        got = Counter(
            e["value"]
            for s in doc["variants"]
            for e in s["attributes"]
            if e["key"] == "lens_strength"
        )
        assert sorted(got) == STRENGTHS, (doc["title"], got)


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype: str) -> None:
    short, checked = [], 0
    for rec in _templates(ptype):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[ptype], (ptype, checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_each_frame_shape_and_rim_draws_its_own_pair() -> None:
    assert "spectacles" in kit.shapes(), "no spectacles shape is registered"
    fill = kit.Fill("solid", "#26406b", "#ffffff")
    drawn = {
        (frame, rim): kit.render("spectacles", fill, params={"frame": frame, "rim": rim})
        for frame in FRAMES
        for rim in ("full", "half")
        # the brow bar is a full rim's: a half-eye has its own bar
        if (frame, rim) != ("browline", "half")
    }
    assert len(set(drawn.values())) == len(drawn), "two frame shapes or rims draw the same pair"


def test_a_half_eye_reader_is_drawn_as_a_half_eye() -> None:
    spec = type_registry.specs().get("reading_glasses")
    assert spec is not None, "no reading glasses spec is registered"
    drawn = [
        (next(v for k, _, v, *_ in r.attrs if k == "frame_style"), dict(r.params)["rim"])
        for r in spec.rows
    ]
    assert {style for style, _ in drawn} == {"Full-Frame", "Half-Eye"}, drawn
    assert [d for d in drawn if (d[0] == "Half-Eye") != (d[1] == "half")] == []
