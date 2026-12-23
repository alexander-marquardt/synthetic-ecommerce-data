"""Names that hold a without word: two brands and three product lines (gen#1293).

A shopper's ``without X`` or ``no X`` excludes X from a search (elastic/prism-retail-and-industrial-old#2285),
so a product whose own NAME holds the word needs a policy that steps aside for it, and that policy
needs real products to step aside for. These rows are them, in food, clothing and hardware:

* two brands whose name holds ``without``: :data:`PIG` (plant-based bacon, sausages and ham) and
  :data:`YOU` (dresses and a blouse). The name is the ``brand`` field, which R&I's ``BRAND``
  vocabulary is built from;
* three product lines of an existing brand whose name holds ``without`` or ``no``: :data:`HAMMER`
  (grab adhesives), :data:`CREASE` (non-iron shirts) and :data:`BUZZ` (decaf coffee). The line is in
  the title and in the product's own ``product_line`` field (exported as ``series``), so a
  vocabulary can be built from it by aggregation, as one is from ``brand``.

Every name is INVENTED, after real names given as inspiration only (gen#1293's comments; the
2026-10-30 no-real-brands ruling), and each was web-searched on 2026-12-01 and found as no brand or
product line (a few appear as marketing copy). Each line and brand sells at least three products,
so a ranking among them shows; each product has two SKUs or more (colors times sizes, or sizes). A food pack's size is its
``net_weight_g``, a content :mod:`pack_scale` draws, never a ``size`` (gen#719's axes).

The rows are ordinary rows of the types they join: each type's spec reads its own with
:func:`rows_of` and the owners they need with :func:`owners_of`. They are templates only (the specs
are not derivable). :func:`table` renders the docs table, ``docs/retail-without-word-names.md``
carries it between two markers, and a test holds the file equal to :func:`table`.
"""

# ruff: noqa: E501 -- data rows read better whole (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.breadth_row import Row
from synthetic_ecommerce_data.domains.retail.dark_blues import NAVY
from synthetic_ecommerce_data.domains.retail.variants import cw

#: The food brand: plant-based meat, the pig left out.
PIG = "Without the Pig"
#: The clothing brand.
YOU = "Without You"
#: The hardware line: a grab adhesive that holds without a nail.
HAMMER = "No Hammer Needed"
#: The clothing line: non-iron shirts.
CREASE = "Without a Crease"
#: The food line: decaf coffee.
BUZZ = "Without the Buzz"

#: The two brands, then the three lines; the test pins the same five.
BRANDS = (PIG, YOU)
LINES = (HAMMER, CREASE, BUZZ)

#: The brands these rows sell and who makes them: the two new brands; the lines' brands are
#: stated where their other rows are.
OWNED = ((PIG, "third_party"), (YOU, "third_party"))

_FD, _CL, _HOME = "Food & Drink", "Clothing", "Home"
_MEAT_FREE = (_FD, "Meat & Fish", "Meat Free")
_COFFEE = (_FD, "Drinks", "Coffee")
_ADHESIVE = (_HOME, "DIY & Car", "Adhesives")
_FORMAL = ("Mens", "Tops", "Shirts", "Formal Shirts")
_SHORT = ("Mens", "Tops", "Shirts", "Short Sleeve Shirts")
_DRESSES = ("Womens", "Dresses")
_BLOUSES = ("Womens", "Shirts & Blouses", "Blouses")
_LETTER = ("XS", "S", "M", "L", "XL")


def _sized(price: float, sizes: tuple[str, ...] = _LETTER) -> tuple[tuple[str, float], ...]:
    return tuple((s, price) for s in sizes)


def _a(key: str, name: str, value: str) -> tuple[str, str, str]:
    return (key, name, value)


#: Every row, grouped by the name it carries.
ROWS: tuple[Row, ...] = (
    # ---- Without the Pig: plant-based meat, two pack weights each (net_weight_g, drawn by pack_scale)
    Row("WWPIG1", f"{PIG} Plant-Based Smoky Bacon Rashers", PIG, _FD, _MEAT_FREE, "Meat Alternative", 2.5,
        "tray", "Smoky plant-based rashers made from soya protein that crisp in the pan like bacon, without the pig.",
        (cw("Red", "#b04a3a", "solid", "#f4f1ea"),), (_a("protein", "Protein", "Soya"), _a("dietary", "Dietary", "Vegan")),
        ((120.0, 2.5), (240.0, 4.5)), label="Rashers", colorless=True, size_key="net_weight_g"),
    Row("WWPIG2", f"{PIG} Plant-Based Sausages", PIG, _FD, _MEAT_FREE, "Meat Alternative", 3.0,
        "tray", "Herby plant-based sausages made from pea protein, for the grill or the pan, without the pig.",
        (cw("Brown", "#a0623a", "solid", "#f4f1ea"),), (_a("protein", "Protein", "Pea"), _a("dietary", "Dietary", "Vegan")),
        ((300.0, 3.0), (600.0, 5.5)), label="Sausages", colorless=True, size_key="net_weight_g"),
    Row("WWPIG3", f"{PIG} Plant-Based Ham Slices", PIG, _FD, _MEAT_FREE, "Meat Alternative", 2.2,
        "tray", "Thin plant-based ham slices for sandwiches, made from wheat and soya protein, without the pig.",
        (cw("Pink", "#e9a0a0", "solid", "#f4f1ea"),), (_a("protein", "Protein", "Wheat and Soya"), _a("dietary", "Dietary", "Vegan")),
        ((100.0, 2.2), (200.0, 3.8)), label="Ham Slices", colorless=True, size_key="net_weight_g"),
    Row("WWPIG4", f"{PIG} Plant-Based Cocktail Sausages", PIG, _FD, _MEAT_FREE, "Meat Alternative", 2.8,
        "tray", "Bite-size plant-based sausages for parties and lunch boxes, without the pig.",
        (cw("Orange", "#c8783a", "solid", "#f4f1ea"),), (_a("protein", "Protein", "Pea"), _a("dietary", "Dietary", "Vegan")),
        ((180.0, 2.8), (360.0, 5.0)), label="Cocktail Sausages", colorless=True, size_key="net_weight_g"),
    # ---- Without You: dresses and a blouse, colors times letter sizes
    Row("WWYOU1", f"{YOU} Tiered Midi Dress", YOU, _CL, (*_DRESSES, "Midi Dresses"), "Dress", 45.0,
        "dress", "A tiered midi dress in a soft crepe, with a V neck and a swishy hem.",
        (cw("Black", "#2a2a2e"), cw("Emerald", "#1f7a55")), (_a("length", "Length", "Midi"),),
        _sized(45.0), params=(("neckline", "v_neck"), ("features", "tiered"))),
    Row("WWYOU2", f"{YOU} Smocked Maxi Dress", YOU, _CL, (*_DRESSES, "Maxi Dresses"), "Dress", 55.0,
        "dress", "A smocked maxi dress with a square neck, light enough for summer evenings.",
        (cw("Red", "#b8322e"), cw("Navy", NAVY)), (_a("length", "Length", "Maxi"),),
        _sized(55.0), params=(("neckline", "square"), ("features", "smocked"))),
    Row("WWYOU3", f"{YOU} Cowl Neck Slip Mini Dress", YOU, _CL, (*_DRESSES, "Mini Dresses"), "Dress", 39.0,
        "dress", "A satin slip mini dress with a draped cowl neck and thin straps.",
        (cw("Champagne", "#e8d6b0"), cw("Black", "#2a2a2e")), (_a("length", "Length", "Mini"),),
        _sized(39.0), params=(("neckline", "cowl"),)),
    Row("WWYOU4", f"{YOU} Ruffle Blouse", YOU, _CL, _BLOUSES, "Blouse", 32.0,
        "blouse", "A floaty blouse with a ruffled collar and buttoned cuffs.",
        (cw("Ivory", "#f2ead8"), cw("Blush", "#f0c4c0")), (),
        _sized(32.0)),
    # ---- No Hammer Needed: grab adhesives of an existing DIY brand, a small tube, a tube and a cartridge each
    Row("WWHAM1", f"Brackenmere Home {HAMMER} Original Grab Adhesive", "Brackenmere Home", _HOME, _ADHESIVE, "Grab Adhesive", 4.5,
        "squeeze_bottle", "A solvent free grab adhesive that fixes skirting, panels and hooks without a nail or a hammer.",
        (cw("White", "#f4f1ea", "solid", "#9a9ca0"),), (_a("adhesive_type", "Adhesive type", "Grab"), _a("finish", "Finish", "White")),
        ((40.0, 3.0), (75.0, 4.5), (290.0, 7.5)), label="Original Adhesive", colorless=True, size_key="net_volume_ml", product_line=HAMMER),
    Row("WWHAM2", f"Brackenmere Home {HAMMER} Extra Strong Grab Adhesive", "Brackenmere Home", _HOME, _ADHESIVE, "Grab Adhesive", 5.5,
        "squeeze_bottle", "An extra strong grab adhesive for heavy fixings such as shelves and stair nosings, without a nail.",
        (cw("Grey", "#9a9ca0", "solid", "#2a2a2e"),), (_a("adhesive_type", "Adhesive type", "Grab"), _a("finish", "Finish", "Grey")),
        ((40.0, 3.75), (75.0, 5.5), (290.0, 9.0)), label="Strong Adhesive", colorless=True, size_key="net_volume_ml", product_line=HAMMER),
    Row("WWHAM3", f"Brackenmere Home {HAMMER} Crystal Clear Grab Adhesive", "Brackenmere Home", _HOME, _ADHESIVE, "Grab Adhesive", 6.0,
        "squeeze_bottle", "A clear grab adhesive for glass, mirrors and trims, invisible once set.",
        (cw("Clear", "#dbeaf0", "solid", "#5a6a72"),), (_a("adhesive_type", "Adhesive type", "Grab"), _a("finish", "Finish", "Clear")),
        ((40.0, 4.0), (75.0, 6.0), (290.0, 10.0)), label="Clear Adhesive", colorless=True, size_key="net_volume_ml", product_line=HAMMER),
    Row("WWHAM4", f"Brackenmere Home {HAMMER} Kitchen and Bathroom Grab Adhesive", "Brackenmere Home", _HOME, _ADHESIVE, "Grab Adhesive", 6.5,
        "squeeze_bottle", "A mould resistant grab adhesive for tiles, splashbacks and bath panels in damp rooms.",
        (cw("Blue", "#3f6fb5", "solid", "#f4f1ea"),), (_a("adhesive_type", "Adhesive type", "Grab"), _a("finish", "Finish", "White")),
        ((40.0, 4.25), (75.0, 6.5), (290.0, 11.0)), label="Bath Adhesive", colorless=True, size_key="net_volume_ml", product_line=HAMMER),
    # ---- Without a Crease: non-iron shirts of an existing clothing brand
    Row("WWCRE1", f"Wrenfield {CREASE} Slim Fit Formal Shirt", "Wrenfield", _CL, _FORMAL, "Shirt", 30.0,
        "blouse", "A non-iron cotton formal shirt with a slim fit and a cutaway collar, smooth from the wash.",
        (cw("White", "#ffffff"), cw("Sky Blue", "#8fb8de")), (_a("fit", "Fit", "Slim"), _a("fabric", "Fabric", "Cotton"), _a("finish", "Finish", "Non-Iron")),
        _sized(30.0, ("S", "M", "L", "XL")), product_line=CREASE),
    Row("WWCRE2", f"Wrenfield {CREASE} Regular Fit Formal Shirt", "Wrenfield", _CL, _FORMAL, "Shirt", 32.0,
        "blouse", "A non-iron cotton formal shirt with a regular fit and a classic collar, ready to wear from the wash.",
        (cw("Pink", "#f3c6cf"), cw("Lilac", "#c8b4dc")), (_a("fit", "Fit", "Regular"), _a("fabric", "Fabric", "Cotton"), _a("finish", "Finish", "Non-Iron")),
        _sized(32.0, ("S", "M", "L", "XL")), product_line=CREASE),
    Row("WWCRE3", f"Wrenfield {CREASE} Short Sleeve Shirt", "Wrenfield", _CL, _SHORT, "Shirt", 26.0,
        "blouse", "A non-iron short sleeve shirt with a button down collar, smooth all day.",
        (cw("Navy", NAVY), cw("White", "#ffffff")), (_a("fit", "Fit", "Regular"), _a("fabric", "Fabric", "Cotton"), _a("finish", "Finish", "Non-Iron")),
        _sized(26.0, ("S", "M", "L", "XL")), product_line=CREASE),
    # ---- Without the Buzz: decaf coffee of an existing roaster, two pack weights each
    Row("WWBUZ1", f"Brewhollow Roasters {BUZZ} Decaf Ground Coffee", "Brewhollow Roasters", _FD, _COFFEE, "Coffee", 4.5,
        "tin", "A medium roast decaf, ground for a filter or a cafetiere: all the taste, without the caffeine.",
        (cw("Teal", "#1c7c7d", "solid", "#efe8d8"),), (_a("origin", "Origin", "Colombian"), _a("caffeine", "Caffeine", "Decaffeinated")),
        ((227.0, 4.5), (454.0, 8.0)), label="Decaf Coffee", colorless=True, size_key="net_weight_g", product_line=BUZZ),
    Row("WWBUZ2", f"Brewhollow Roasters {BUZZ} Decaf Coffee Beans", "Brewhollow Roasters", _FD, _COFFEE, "Coffee", 7.0,
        "box", "Whole decaf beans, decaffeinated with water alone and roasted in small batches.",
        (cw("Plum", "#6a2f4a", "solid", "#efe8d8"),), (_a("origin", "Origin", "Brazilian"), _a("caffeine", "Caffeine", "Decaffeinated")),
        ((500.0, 7.0), (1000.0, 13.0)), label="Decaf Beans", colorless=True, size_key="net_weight_g", product_line=BUZZ),
    Row("WWBUZ3", f"Brewhollow Roasters {BUZZ} Decaf Instant Coffee", "Brewhollow Roasters", _FD, _COFFEE, "Coffee", 4.0,
        "jar", "Freeze-dried decaf instant coffee, a smooth evening cup in seconds.",
        (cw("Orange", "#d9782e", "solid", "#2a2a2e"),), (_a("origin", "Origin", "Peruvian"), _a("caffeine", "Caffeine", "Decaffeinated")),
        ((100.0, 4.0), (200.0, 7.0)), label="Instant Coffee", colorless=True, size_key="net_weight_g", product_line=BUZZ),
)  # fmt: skip


def rows_of(product_type: str) -> tuple[Row, ...]:
    """The rows of one product type, for its spec."""
    return tuple(r for r in ROWS if r.product_type == product_type)


def owners_of(product_type: str) -> tuple[tuple[str, str], ...]:
    """The owners a type's rows need stated: the new brands it sells."""
    brands = {r.brand for r in rows_of(product_type)}
    return tuple((b, o) for b, o in OWNED if b in brands)


def name_of(row: Row) -> str:
    """The without name a row carries: its brand, else its product line."""
    return row.brand if row.brand in BRANDS else row.product_line


DOCS_BEGIN = "<!-- without-word-names:begin (generated by without_word_rows.table) -->"
DOCS_END = "<!-- without-word-names:end -->"


def table() -> str:
    """The docs table: one line per row, with the name it carries and the field that holds it."""
    lines = ["| Product | Name | Field | Department |", "|---|---|---|---|"]
    for r in ROWS:
        field = "brand" if r.brand in BRANDS else "product_line (series)"
        lines.append(f"| {r.title} | {name_of(r)} | {field} | {r.department} |")
    return "\n".join(lines)


def write_docs(path: str) -> None:
    """Rewrite the table between the markers of ``path`` (the docs page) from :data:`ROWS`."""
    from pathlib import Path

    p = Path(path)
    head, rest = p.read_text().split(DOCS_BEGIN, 1)
    tail = rest.split(DOCS_END, 1)[1]
    p.write_text(f"{head}{DOCS_BEGIN}\n{table()}\n{DOCS_END}{tail}")


if __name__ == "__main__":  # python3 -m synthetic_ecommerce_data.domains.retail.without_word_rows
    write_docs(
        str(
            __import__("pathlib").Path(__file__).resolve().parents[4]
            / "docs"
            / "retail-without-word-names.md"
        )
    )
