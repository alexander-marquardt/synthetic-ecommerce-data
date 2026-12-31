"""Night lights, toy figures and toy vehicles are drawn as three different products (#1197).

They shared the motif drawings of ``kit_motifs``: a dinosaur night light, a dinosaur figure and a
dinosaur printed on a T-shirt were one flat outline. Every SKU of their built templates is rendered
on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it fills half
the product area, with a highlight and a shadow, at every pack it is sold in. None needs a floor
under half. The other types of the six shapes keep the bytes they had until their own slice of
#1197 redraws them and takes its line out of :data:`KEPT`."""

from __future__ import annotations

import collections
import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

FLOOR = 0.50
COLOR = re.compile(r"#[0-9a-f]{6}")
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Night Light", "bird"): (1, 2),
    ("Night Light", "cat"): (1, 2),
    ("Night Light", "dinosaur"): (2, 3),
    ("Night Light", "star"): (17, 21),
    ("Night Light", "whale"): (1, 1),
    ("Toy Figure", "bird"): (1, 2),
    ("Toy Figure", "cat"): (2, 4),
    ("Toy Figure", "dinosaur"): (3, 6),
    ("Toy Figure", "whale"): (2, 3),
    ("Toy Vehicle", "car"): (10, 73),
}
#: Another type of one of the shapes -> the first 40 digits of the digest of its pictures.
KEPT: dict[tuple[str, str], str] = {
    ("Bath Toy", "bird"): "481b853a458d246bf5a7b8cd791de34284edd940",
    ("Bath Toy", "cat"): "06628c981bdf4dcea99133b6aae95e645689b9e3",
    ("Bath Toy", "dinosaur"): "8f54ada4326849b628ade02bb8ae40766fb87d5f",
    ("Bath Toy", "whale"): "5d1d12cdc0a8c6caa1bd20f8d33f4725693ed26f",
    ("Christmas Decoration", "star"): "0782c538a617a2f27c7b753251dcd5936d4294e1",
    ("Soft Toy", "bird"): "7760daa2c2fb386a278d3a2e48b68eac4f68977e",
    ("Soft Toy", "cat"): "71a9909d007ca01a4b082122167378904632936b",
    ("Soft Toy", "dinosaur"): "63f2d5a2026a4894512e3d85d242faf59d1f5fc8",
    ("Soft Toy", "star"): "6f7888711634ee3c4f8a99f7ccc9c317d8d84dd0",
    ("Soft Toy", "whale"): "cb9ce2acef897d368bed2896012f9686538dc9b9",
}


@functools.cache
def _toys() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(ptype: str, shape: str) -> list[dict]:
    found = _toys()[ptype, shape]
    assert found, f"no built template is a {ptype} drawn as a {shape}"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype, shape)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[ptype, shape]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_a_night_light_and_a_figure_of_one_animal_are_two_drawings():
    for shape in ("bird", "cat", "dinosaur", "whale"):
        outlines = {
            ptype: {
                COLOR.sub("", _svg(rec, sku))
                for rec in _records(ptype, shape)
                for sku in rec["skus"]
            }
            for ptype in ("Night Light", "Toy Figure")
        }
        assert all(outlines.values()), shape
        assert outlines["Night Light"].isdisjoint(outlines["Toy Figure"]), shape


@pytest.mark.parametrize(("ptype", "shape"), KEPT)
def test_another_type_of_the_shape_keeps_its_pictures(ptype, shape):
    digest = hashlib.sha256()
    for rec in _records(ptype, shape):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest()[:40] == KEPT[ptype, shape]
