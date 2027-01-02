"""The builds work a repeated answer out once, and the answer is the same (#790).

Most of the suite's time is catalog builds. A profile of the two that run most often, the default
industrial build and the retail ``scale.templates()``, showed the same small questions asked up to
three million times for a few thousand different inputs. Each is now answered once. These tests
hold both halves: the work is done once, and no caller sees another's result or a changed one. The
builds' own bytes are held by ``tests/test_catalog_golden.py`` and the retail build tests.
"""

from __future__ import annotations

import inspect
import json
from collections import Counter

import pytest

from synthetic_ecommerce_data import picture_manifest
from synthetic_ecommerce_data.core import brands, dimensions, domain, entry, formats, letter_case
from synthetic_ecommerce_data.domains.retail import (
    colorwords,
    kit,
    main_colors,
    scale,
    scale_text,
    sheet_extent,
    stable_ids,
    type_colors,
)
from synthetic_ecommerce_data.picture_products import book, shipped, writer


@pytest.mark.parametrize(
    "cached, size, args",
    [
        (letter_case.sentence_case, 16_384, ("Handle Material #790",)),
        (entry.sanitize, 16_384, ("Milling Dia. #790",)),
        (entry._split, 65_536, ("Overall Length #790", '1-3/8"', None)),
        (dimensions._parse_length, 65_536, ("1-3/8 in",)),
        (formats.format_length_best, 65_536, (1.375, formats.IMPERIAL_CANONICAL)),
        (colorwords.split, 16_384, ("Navy Stripe",)),
        (scale_text._name_pattern, 16_384, ("Arncliffe",)),
        (scale_text._swap_pattern, 16_384, ("Hook & Loop",)),
        (sheet_extent._group_outer, 2_048, (((0.0, 0.0), (9.0, 0.0), (4.0, 1.0), (9.0, 9.0)),)),
    ],
    ids=lambda v: getattr(v, "__name__", ""),
)
def test_a_repeated_question_is_answered_once_and_the_same(cached, size, args) -> None:
    """``size`` bounds what is kept: a large build cannot grow it without end, and a default build
    fits (``scale.build`` to the ceiling asks for 4,536 names, its most)."""
    cached.cache_clear()
    first = cached(*args)
    assert first is not None
    assert cached(*args) == first == cached.__wrapped__(*args)
    info = cached.cache_info()
    assert (info.misses, info.hits, info.maxsize) == (1, 1, size)


def test_an_entry_s_parts_are_the_callers_own() -> None:
    want = {"value": "1-3/8", "unit_code": "INH", "value_canonical": 34.925}
    first = entry.split("Overall Length", '1-3/8"')
    assert first == want
    first["value"] = "edited"
    assert entry.split("Overall Length", '1-3/8"') == want


@pytest.mark.parametrize("value", [3, None, ['3/8"']])
def test_a_length_that_is_not_a_string_is_still_refused_as_one(value) -> None:
    with pytest.raises(dimensions.DimensionParseError, match="expected a catalog string"):
        dimensions.parse_length(value)


def test_the_brands_of_a_type_are_the_ones_that_make_it() -> None:
    types = [t for d in domain.domains() for t in d.brand_families()]
    assert len(types) > 100
    for type_key in types:
        made = tuple(b for b in brands.BRAND_BOOK if b.makes(type_key))
        assert brands.brands_for(type_key) == made, type_key


def test_a_digest_is_the_hash_of_the_sorted_compact_json() -> None:
    parts = ("pick", {"b": 1, "a": ("é", 2.5)}, None, type_colors)
    text = json.dumps(parts, sort_keys=True, default=str, separators=(",", ":"))
    assert stable_ids.digest(*parts) == stable_ids.hashlib.sha256(text.encode()).hexdigest()


def test_the_longest_listed_prefix_of_a_path_names_its_colors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    listed = {("Home",): (("Red",), "a reason"), ("Home", "Hobs"): (("White",), "a reason")}
    monkeypatch.setattr(type_colors, "RESTRICTED", listed)
    assert type_colors.allowed_for(["Home", "Hobs", "Gas"]) == ("White",)
    assert type_colors.allowed_for(("Home", "Hobs")) == ("White",)
    assert type_colors.allowed_for(["Home", "Ovens"]) == ("Red",)
    assert type_colors.allowed_for("Home") == ("Red",)
    assert type_colors.allowed_for(["Garden", "Home"]) is None


def test_the_shipped_ids_are_the_documents_ids_with_no_document_written(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    want = [d["product_id"] for d in shipped.docs()]
    assert len(want) > 10_000

    def refuse(*args, **kwargs):
        raise AssertionError("the ids wrote a document")

    monkeypatch.setattr(writer, "_written", refuse)
    assert writer.ids(shipped.pictures()) == want


def test_a_drawing_s_signature_is_read_once(monkeypatch: pytest.MonkeyPatch) -> None:
    writer._parameters.cache_clear()
    read: Counter = Counter()
    real = inspect.signature

    def signature(draw):
        read[draw] += 1
        return real(draw)

    monkeypatch.setattr(writer.inspect, "signature", signature)
    assert book.TYPES, "the book describes no type"
    for type_ in book.TYPES:
        own = real(kit._draw(type_)).parameters
        want = {part: own[part].default for part in picture_manifest.TYPES[type_]}
        assert writer.defaults(type_) == writer.defaults(type_) == want, type_
    assert read and set(read.values()) == {1}


def test_the_main_colors_group_the_templates_once_whatever_they_lack(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tpls = scale.templates()
    short = [
        r
        | {"color_options": [c for c in r["color_options"] if c["color"] != "Red"]}
        | {"skus": [s for s in r["skus"] if s.get("color") != "Red"]}
        for r in tpls
        if r.get("color_options")
    ]
    plain = [v for v in main_colors.groups(short).values() if not all(map(main_colors._printed, v))]
    short = [r for styles in plain[:60] for r in styles]
    assert len(main_colors.missing(short)) > 5
    calls = []
    real = main_colors.groups

    def groups(styles):
        calls.append(1)
        return real(styles)

    monkeypatch.setattr(main_colors, "groups", groups)
    done = main_colors.complete(short)
    assert len(calls) == 2, "one for what is missing, one for the styles that take it"
    assert not main_colors.missing(done)
    assert [r["product_id"] for r in done] == [r["product_id"] for r in short]


def test_a_drawing_gathers_each_group_s_points_once(monkeypatch: pytest.MonkeyPatch) -> None:
    sheet_extent._group_outer.cache_clear()
    sheet_extent._local_points.cache_clear()
    group = '<g><rect x="10" y="20" width="30" height="40"/><path d="M50 60L70 80L50 80Z"/></g>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg"><g transform="scale(2)">{group}</g></svg>'
    calls = []
    real = sheet_extent._outer

    def outer(points):
        calls.append(1)
        return real(points)

    monkeypatch.setattr(sheet_extent, "_outer", outer)
    first = sheet_extent.reach(svg)
    made = len(calls)
    assert first == (20.0, 40.0, 140.0, 160.0) and made > 0
    assert sheet_extent.reach(svg) == first
    assert len(calls) == made, "the second look at one drawing worked its outline out again"


def test_a_swap_through_the_kept_pattern_rewrites_the_text() -> None:
    text = "An Oak & Ash table, oak and ash legs"
    assert scale_text._swap(text, "Oak & Ash", "Pine") == "A Pine table, pine legs"


def test_a_picture_product_s_code_is_eight_characters_of_its_hash() -> None:
    first = writer.described(shipped.pictures())[0]
    digest = stable_ids.digest("picture-product", first.image_id).upper()
    assert writer.ids([first]) == [f"BRD-PC{digest[:8]}"] == [writer.doc(first)["product_id"]]
