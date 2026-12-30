"""Mutation rows for the ingredient lists outside the grocery build (#1518).

Each row plants one defect in the labels or in the pass and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "label lists:"`` re-runs the rows). A row is
``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "label lists"
_T = "tests/test_label_lists_1518.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "label lists: a SKU states no list of its own",
        "label_lists.py",
        'skus.append(sku | own | {"ingredients": label_list(text, rec["product_id"])})',
        "skus.append(sku | own)",
        f"{_T} -k one_ingredient",
        "each SKU carries the list",
        _ROOT,
    ),
    Row(
        "label lists: a grocery style's list is overwritten",
        "label_lists.py",
        'if label is None or "ingredients" in rec:',
        "if label is None:",
        f"{_T} -k leaves_a_list",
        "a style that has a list keeps it",
        _ROOT,
    ),
    Row(
        "label lists: a granola lists its flavor before its grain",
        "label_lists.py",
        'return f"{grain}, {flavor}"',
        'return f"{flavor}, {grain}"',
        f"{_T} -k own_grain_and_flavor",
        "the heaviest ingredient leads",
        _ROOT,
    ),
    Row(
        "label lists: a SKU lists the style's last flavor, not its own",
        "label_lists.py",
        "return stated | own | words",
        "return stated | words",
        f"{_T} -k own_flavor",
        "a SKU of a two-flavor style lists its own flavor",
        _ROOT,
    ),
    Row(
        "label lists: a style with nothing shared states an empty list",
        "label_lists.py",
        '({"ingredients": base} if base else {})',
        '{"ingredients": base}',
        f"{_T} -k nothing_in_common",
        "no shared ingredient, no list on the style",
        _ROOT,
    ),
    Row(
        "label lists: a one-off with no row is given another's list",
        "label_lists.py",
        'raise KeyError(values["title"])',
        "return found",
        f"{_T} -k one_off_with_no_row",
        "a new one-off needs its row",
        _ROOT,
    ),
    Row(
        "label lists: an instant coffee is ground coffee",
        "label_lists.py",
        'if "Instant" in values["title"]:',
        'if "Instant" in values["description"]:',
        f"{_T} -k coffee_lists_what",
        "a coffee lists what its title says",
        _ROOT,
    ),
    Row(
        "label lists: a small build is not labeled",
        "scale.py",
        "return Scaled(label_lists.complete(records), {})",
        "return Scaled(records, {})",
        f"{_T} -k stops_among_the_templates",
        "a build that ends among the templates carries the lists",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
