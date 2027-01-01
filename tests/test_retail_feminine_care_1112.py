"""Feminine care: sanitary pads, tampons and panty liners under ``Health`` (gen#1112, slice 1).

The served index held no feminine-care product, so the query 'pads' found only incontinence pads,
and 'tampons' found nothing. This slice adds three Health types under ``Health > Feminine Care``,
each a derivable spec drawn by its own shape of :mod:`kit_health_feminine`. A style's SKUs are
its pack counts, and its title shows its axes: a pad's thickness, absorbency and wings, a
tampon's absorbency and applicator, a liner's length and scent. The issue asks for about 600 SKUs
between them; the ceiling build must hold 95% of that.

Each type also passes Health's per-type gates (``docs/retail-health.md``): uniqueness, census,
byte-determinism and a golden slice, read as in ``tests/test_retail_health_care_968.py``. Rewrite
a slice with ``uv run python tests/test_retail_feminine_care_1112.py``.
"""

from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import subprocess
import sys

import pytest

from retail_ceiling import ceiling_build
from retail_golden import check_golden
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.core.standard import check_catalog
from synthetic_ecommerce_data.domains.retail import kit, line_grammar, scale, type_registry
from test_retail_health_vitamins_968 import _DIGEST, CLAIM, SLICES, _slice_path, _slice_text

ROOT = "Health"
PARENT = ("Health", "Feminine Care")
#: Each type's shape and the attribute keys its title shows (its axes).
TYPES = {
    "sanitary_pads": ("sanitary_pad_pack", ("pad_thickness", "pad_absorbency", "pad_wings")),
    "tampons": ("tampon_box", ("tampon_absorbency", "tampon_applicator")),
    "panty_liners": ("liner_pack", ("liner_length", "scent")),
}
KEYS = tuple(TYPES)
#: About 600 SKUs between the three (the issue's target), 95% of it at the ceiling.
TARGET = 570
#: Each query of the PR's list and the product types every Health title holding it belongs to.
QUERIES = {
    "pads": {"Sanitary Pads", "Incontinence Pads"},
    "sanitary pads": {"Sanitary Pads"},
    "tampons": {"Tampons"},
    "panty liners": {"Panty Liners"},
}


def _spec(key: str) -> type_registry.TypeSpec:
    return type_registry.specs()[key]


def _mine(ceiling, key: str) -> list[dict]:
    return [r for r in ceiling.records if r["product_type"] == _spec(key).product_type]


def _holds(title: str, query: str) -> bool:
    return re.search(rf"\b{re.escape(query)}\b", title, re.I) is not None


@pytest.fixture(scope="module")
def ceiling():
    return ceiling_build()


def test_the_three_feminine_care_types_are_registered() -> None:
    assert sorted(set(KEYS) - set(type_registry.specs())) == []


def test_the_ceiling_holds_about_600_feminine_care_skus(ceiling) -> None:
    skus = sum(r["sku_count"] for r in ceiling.records if tuple(r["category_path"][:2]) == PARENT)
    assert skus >= TARGET


@pytest.mark.parametrize("query", sorted(QUERIES))
def test_each_query_finds_its_own_family_in_health(query: str, ceiling) -> None:
    """'pads' becomes a query of two Health families (a third, cotton pads, is slice 2's), and
    'tampons', 'sanitary pads' and 'panty liners' each find their own."""
    found = {r["product_type"] for r in ceiling.records
             if r["category_path"][0] == ROOT and _holds(r["title"], query)}  # fmt: skip
    assert found == QUERIES[query]


@pytest.mark.parametrize("key", KEYS)
def test_the_type_is_a_derivable_health_spec_with_its_axes_and_shape(key: str) -> None:
    spec = _spec(key)
    shape, axes = TYPES[key]
    assert spec.department == ROOT
    assert spec.derivable
    assert len(spec.rows) >= 6
    assert len({r.brand for r in spec.rows}) >= 3
    for row in (*spec.rows, *(d.row for d in spec.decoys)):
        assert row.path == (*PARENT, spec.product_type), row.code
        assert row.product_type == spec.product_type, row.code
        assert row.shape == shape and shape in kit.shapes(), row.code
        assert row.colorless and row.size_key == "piece_count", row.code
        values = {k: str(v) for k, _n, v in row.attrs}
        assert sorted(values) == sorted(axes), row.code
        for k in axes:  # the title shows each axis, so the scaled build may swap it
            assert _holds(row.title, values[k]), (row.code, k)
        # Each drawing param is an attribute value of the row, so a derived style that swaps
        # the value draws what it states (gen#512).
        lowered = {v.lower() for v in values.values()}
        assert len(row.params) == len(axes) and all(v in lowered for _p, v in row.params), row.code
        prices = [p for _s, p in row.sizes]
        assert prices == sorted(prices) and len(set(prices)) == len(prices), row.code
    for k in axes:  # every axis has two values or more across the type's rows
        assert len({dict((a, str(v)) for a, _n, v in r.attrs)[k] for r in spec.rows}) >= 2, k


@pytest.mark.parametrize("key", KEYS)
def test_each_param_value_of_the_shape_draws_a_different_figure(key: str) -> None:
    """A param no drawing shows would let a derived style state what its picture does not."""
    spec = _spec(key)
    fill = kit.Fill("solid", "#ffffff", "#2a2a2e")
    for param in {p for r in spec.rows for p, _v in r.params}:
        values = sorted({v for r in spec.rows for p, v in r.params if p == param})
        drawn = {v: kit.render(TYPES[key][0], fill, uid="f", params={param: v}) for v in values}
        assert len(drawn) >= 2
        assert len(set(drawn.values())) == len(drawn), (param, sorted(drawn))


@pytest.mark.parametrize("key", KEYS)
def test_no_title_or_description_makes_a_medical_claim(key: str) -> None:
    docs = _spec(key).docs()
    claims = [
        f"{d['product_id']}: {m.group(0)!r}"
        for d in docs
        for m in [CLAIM.search(f"{d['title']} {d['description']}")]
        if m
    ]
    assert docs and claims == []


@pytest.mark.parametrize("key", KEYS)
def test_the_type_plants_text_match_decoys(key: str) -> None:
    decoys = _spec(key).decoys
    assert len(decoys) >= 2
    assert all(1 <= d.cls <= 7 for d in decoys)
    for d in decoys:
        assert d.query.split()[0].lower() in d.row.title.lower(), d.row.code


def test_the_feminine_care_text_takes_no_lead_word_from_another_family() -> None:
    """A lead word any template's text uses leaves its family's deal (#851), and the rest are
    dealt again, so one such word moves every brand's models in that family. The first build
    titled a decoy "Maxi Bloom", which took garden's "Bloom" and moved every garden golden slice
    and Fenwold Nursery's "Plot" series."""
    tpls = scale.templates()
    mine = [r for r in tpls if tuple(r["category_path"][:2]) == PARENT]
    rest = [r for r in tpls if tuple(r["category_path"][:2]) != PARENT]
    leads = {
        w.lower()
        for fam in line_grammar._NUMBERED.values()
        for w in (*fam.leads, *fam.grocery_leads)
    }  # fmt: skip
    new = line_grammar.text_words(mine) - line_grammar.text_words(rest)
    assert mine and not new & leads, sorted(new & leads)


@pytest.mark.parametrize("key", KEYS)
def test_the_ceiling_sells_the_type_with_derived_styles(key: str, ceiling) -> None:
    assert len(_mine(ceiling, key)) > 3 * len(_spec(key).rows)


@pytest.mark.parametrize("key", KEYS)
def test_uniqueness_no_id_sku_or_title_is_shared_within_the_type(key: str, ceiling) -> None:
    mine = _mine(ceiling, key)
    for field in ("product_id", "title"):
        values = [r[field] for r in mine]
        assert [v for v, n in collections.Counter(values).items() if n > 1] == []
    skus = [s["sku"] for r in mine for s in r["skus"]]
    assert [s for s, n in collections.Counter(skus).items() if n > 1] == []


@pytest.mark.parametrize("key", KEYS)
def test_census_the_type_meets_the_output_standard_under_health(key: str, ceiling) -> None:
    docs = scale.documents(scale.Scaled(_mine(ceiling, key), {}))
    assert check_catalog(docs, one_class_per_key=True, text_exempt=scale.TEXT_EXEMPT) == []
    assert {tuple(d["category_path"][:2]) for d in docs} == {tuple(map(sentence_case, PARENT))}


@pytest.mark.parametrize("key", KEYS)
def test_byte_determinism_two_hash_seeds_build_the_same_bytes(key: str) -> None:
    digests = set()
    for seed in ("0", "1"):
        env = {**os.environ, "PYTHONHASHSEED": seed}
        out = subprocess.run(
            [sys.executable, "-c", _DIGEST, key],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        digests.add(out.stdout.strip())
    here = hashlib.sha256(
        json.dumps(
            sorted(_spec(key).docs(), key=lambda d: d["product_id"]), sort_keys=True
        ).encode()
    ).hexdigest()
    assert digests == {here}


@pytest.mark.parametrize("key", KEYS)
def test_the_committed_golden_slice_is_a_fresh_build(key: str) -> None:
    path = _slice_path(key)
    assert path.is_file(), f"no golden slice at {path}: run this file as a script"
    check_golden(_slice_text(key), path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    SLICES.mkdir(parents=True, exist_ok=True)
    for _key in KEYS:
        _slice_path(_key).write_text(_slice_text(_key), encoding="utf-8")
        print(_slice_path(_key))
