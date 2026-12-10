"""Mutation rows for one product, one picture (gen#1023). Each row plants one defect that counts
the wrong products as sharing a picture (a price tells two apart again, the angle splits one
range) and names the test that must go red. ``mutation_check.py`` turns them into ``Mutation``
rows named ``picture sharing: ...`` (``--only "picture sharing:"`` re-runs them).
"""

from __future__ import annotations

from mutation_row import RETAIL_DRAWINGS, Row

_T = "tests/test_picture_sharing_1023.py"

ROWS: list[tuple[str, str, str, str, str]] = [
    (
        "a price tells two products apart again",
        "return json.dumps([drawn, ",
        'return json.dumps([rec["price"], drawn, ',
        f"{_T}::test_neither_price_nor_title_tells_two_products_apart",
        "a price is not a picture",
    ),
    (
        "a title tells two products apart",
        "return json.dumps([drawn, ",
        'return json.dumps([rec["title"], drawn, ',
        f"{_T}::test_neither_price_nor_title_tells_two_products_apart",
        "a title is not a picture",
    ),
    (
        "the brand is not in the picture",
        '_hero(rec), rec["brand"], orientation.drawn_angle(rec))',
        "_hero(rec), orientation.drawn_angle(rec))",
        f"{_T}::test_another_brand_draws_another_picture",
        "another brand's mark is another picture",
    ),
    (
        "the angle is not in the picture",
        'rec["brand"], orientation.drawn_angle(rec))',
        'rec["brand"])',
        f"{_T}::test_the_angle_separates_two_ranges_and_never_one_range",
        "the angle separates two ranges",
    ),
    (
        "the angle splits one range in two",
        "pictures[picture] > 1 or ranges[in_range] > 1",
        "pictures[picture] > 1",
        f"{_T}::test_the_angle_separates_two_ranges_and_never_one_range",
        "the angle never separates one range",
    ),
    (
        "the key reads colors the hero does not show",
        'drawn = colorway_drawing(rec, rec["skus"][0])',
        'drawn = drawing_spec(rec, rec["skus"][0])',
        f"{_T}::test_a_color_the_hero_does_not_show_separates_nothing",
        "the key is what the hero renders",
    ),
    (
        "a product's SKUs count as products that share its picture",
        "keys = [(picture_key(r), range_key(r)) for r in recs]",
        'keys = [(picture_key(r), range_key(r)) for r in recs for _ in r["skus"]]\n'
        '    recs = [r for r in recs for _ in r["skus"]]',
        f"{_T}::test_the_skus_of_one_product_never_share_a_picture_with_it",
        "a product's own SKUs share its picture",
    ),
]

# Found by ``mutation_row.discover``: the prefix of the rows' names and the rows in one shape.
PREFIX = "picture sharing"


def rows() -> list[Row]:
    return [
        Row(name, "scale_measures.py", old, new, test, prop, RETAIL_DRAWINGS)
        for name, old, new, test, prop in ROWS
    ]
