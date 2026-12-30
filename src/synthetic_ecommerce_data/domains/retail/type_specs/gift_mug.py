"""Mugs (gen#425, a spec by gen#351; gift and everyday by gen#1522): Gifts > Mugs.

The Gifts department held photo frames, keyrings, candles, wrapping paper and bags, and a search
for a mug found none. The spec sells two kinds of mug, drawn by :func:`kit_gifts.gift_mug`:

- **Gift mugs**, only at ``Gifts > Mugs``: a printed slogan or occasion (Happy Birthday, Thank
  You Teacher, two birthday mugs of invented parody films and one of the Barry Plotter films,
  gen#925) and a personalised initial. Each
  description says who and what occasion the mug is for, and the slogan is printed, readable,
  on the drawing (its ``slogan`` param).
- **Everyday mugs that are good gifts too** (:data:`EVERYDAY`): a handmade or gift-boxed mug, an
  enamel or a pattern mug. :mod:`multi_path` files them at ``Home > Kitchen & Dining >
  Drinkware > Mugs`` as well. Every other mug of the catalogue is an everyday mug of the Home
  path only.

The material, the capacity (in millilitres, a measured entry) and whether it is dishwasher safe
are structured entries; the SKUs are the six main colors (gen#275). Not derivable: authored rows
only. Every name here, the parody films' too, is invented.
"""

# ruff: noqa: E501 -- authored descriptions read better whole (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_gifts  # noqa: F401 -- registers gift_mug
from synthetic_ecommerce_data.domains.retail.barry_plotter import NAME as BARRY_PLOTTER
from synthetic_ecommerce_data.domains.retail.gifts_rows import (
    CALDERBY,
    DEPARTMENT,
    HEARTH,
    LANTERNBY,
    MUG_PATH,
    SIX_COLORS,
    THISTLE,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Row, TypeSpec, a


def _ml(n: int) -> tuple[str, str, str, str, float]:
    """A capacity in millilitres: the same entry the tableware rows use."""
    return ("capacity", "Capacity", str(n), "MLT", float(n))


def _mug(
    code: str,
    title: str,
    brand: str,
    price: float,
    design: str,
    material: str,
    ml: int,
    dishwasher: str,
    description: str,
    slogan: str = "",
) -> Row:
    params = (("design", design), ("material", material))
    return Row(
        code, title, brand, DEPARTMENT, MUG_PATH, "Mug", price, "gift_mug", description,
        SIX_COLORS,
        (a("material", "Material", material.title()), _ml(ml), a("design", "Design", design.title()),
         a("dishwasher_safe", "Dishwasher safe", dishwasher)),
        params=(*params, ("slogan", slogan)) if slogan else params,
    )  # fmt: skip


def _gift(
    code: str, slogan: str, brand: str, price: float, material: str, ml: int, description: str
) -> Row:
    """A gift mug printed with ``slogan``, titled by it."""
    return _mug(
        code, f"{slogan} Mug", brand, price, "slogan", material, ml, "Yes", description, slogan
    )


SPEC = TypeSpec(
    key="gift_mug",
    department=DEPARTMENT,
    product_type="Mug",
    rows=(
        # -- Gift mugs: Gifts > Mugs only --
        _mug("GMGSLOG", "Slogan Ceramic Mug", LANTERNBY, 8.0, "slogan", "ceramic", 350, "Yes",
             "A 350 ml ceramic mug printed with a cheerful slogan, Have a Lovely Day, a gift for a colleague or a friend.",
             "Have a Lovely Day"),
        _mug("GMGINIT", "Personalised Initial Mug", HEARTH, 12.0, "initial", "stoneware", 400, "Yes",
             "A 400 ml stoneware mug with a large initial on the side, to give as a personalised gift for a friend whose name starts with it."),
        _gift("GMGHBDY", "Happy Birthday", LANTERNBY, 9.0, "ceramic", 330,
              "A 330 ml ceramic mug printed with Happy Birthday in big letters, a birthday gift for a friend or a relative, sold in a gift box."),
        _gift("GMGBEST", "You're the Best", HEARTH, 9.0, "stoneware", 400,
              "A 400 ml stoneware mug that says You're the Best, a thank-you gift for a friend, a partner or a helpful neighbor."),
        _gift("GMGBOSS", "World's Okayest Boss", THISTLE, 10.0, "ceramic", 330,
              "A 330 ml ceramic mug printed with World's Okayest Boss, a joke gift for a manager on a birthday or a leaving day."),
        _gift("GMGTCHR", "Thank You Teacher", CALDERBY, 8.0, "ceramic", 300,
              "A 300 ml ceramic mug printed with Thank You Teacher, an end-of-year gift for a teacher from the class, sold in a gift box."),
        _gift("GMGRETI", "Happy Retirement", LANTERNBY, 11.0, "stoneware", 450,
              "A 450 ml stoneware mug printed with Happy Retirement, a retirement gift for a colleague on the last day at work, sold in a gift box."),
        _gift("GMGNDAD", "New Dad", HEARTH, 9.0, "ceramic", 400,
              "A 400 ml ceramic mug printed with New Dad, a gift for a father on the birth of his first baby."),
        _gift("GMGBMUM", "Best Mum Ever", CALDERBY, 9.0, "stoneware", 350,
              "A 350 ml stoneware mug printed with Best Mum Ever, a gift for a mother on Mother's Day or her birthday."),
        _gift("GMGGDAD", "Best Grandad Ever", THISTLE, 9.0, "stoneware", 450,
              "A 450 ml stoneware mug printed with Best Grandad Ever, a gift for a grandfather on Father's Day or his birthday."),
        _gift("GMGMRMS", "Mr and Mrs", LANTERNBY, 12.0, "ceramic", 300,
              "A 300 ml ceramic mug printed with Mr and Mrs, a wedding or anniversary gift for a newly married couple, sold in a gift box."),
        _gift("GMGLOVE", "Love You Lots", HEARTH, 8.0, "ceramic", 330,
              "A 330 ml ceramic mug printed with Love You Lots, a Valentine's Day gift for a partner."),
        # The parody films: invented names, a play on a famous one, and nothing else of it.
        _gift("GMGWART", "Star Warts Birthday", THISTLE, 10.0, "ceramic", 330,
              "A 330 ml ceramic mug printed with Star Warts Birthday and a rocket of space toads, a birthday gift for a young fan of the Star Warts films."),
        _gift("GMGRINK", "Lord of the Rinks Birthday", CALDERBY, 10.0, "stoneware", 400,
              "A 400 ml stoneware mug printed with Lord of the Rinks Birthday and a pair of ice skates, a birthday gift for a fan of the Lord of the Rinks films."),
        _gift("GMGBPLT", f"{BARRY_PLOTTER} Birthday", LANTERNBY, 10.0, "ceramic", 330,
              f"A 330 ml ceramic mug printed with {BARRY_PLOTTER} Birthday, a birthday gift for a young fan of the {BARRY_PLOTTER} films."),
        # -- Everyday mugs that are good gifts too: Gifts > Mugs and Home (EVERYDAY) --
        _mug("GMGPATT", "Spotted Pattern Mug", THISTLE, 9.0, "pattern", "ceramic", 300, "Yes",
             "A 300 ml ceramic mug covered in small spots, with a comfortable handle."),
        _mug("GMGENAM", "Classic Enamel Mug", CALDERBY, 10.0, "plain", "enamel", 350, "No",
             "A 350 ml enamel mug with a rolled rim and a plain finish; wash it by hand."),
        _mug("GMGHAND", "Handmade Glazed Mug", THISTLE, 16.0, "plain", "stoneware", 350, "Yes",
             "A 350 ml stoneware mug thrown by hand and dipped in a deep glaze, for everyday tea or coffee, and a good present for someone who likes handmade things."),
        _mug("GMGSATN", "Satin Glaze Stoneware Mug", HEARTH, 14.0, "plain", "stoneware", 400, "Yes",
             "An everyday 400 ml stoneware mug with a soft satin glaze, sold in a gift box."),
        _mug("GMGSPKL", "Hand-Thrown Spotted Mug", CALDERBY, 15.0, "pattern", "stoneware", 300, "Yes",
             "A 300 ml hand-thrown stoneware mug painted with small spots, for the morning coffee, and wrapped in tissue in a gift box."),
        _mug("GMGFINE", "Fine Ceramic Mug", LANTERNBY, 13.0, "plain", "ceramic", 300, "Yes",
             "A thin-walled 300 ml ceramic mug with a glossy finish, for everyday tea, sold in a gift box."),
        _mug("GMGCAMP", "Enamel Camping Mug", CALDERBY, 12.0, "plain", "enamel", 400, "No",
             "A 400 ml enamel mug with a rolled rim, for the kitchen or the campsite, sold in a gift tin; wash it by hand."),
    ),
)  # fmt: skip

#: The everyday mugs that are good gifts too: filed at Home as well (:mod:`multi_path`).
EVERYDAY = frozenset({"GMGPATT", "GMGENAM", "GMGHAND", "GMGSATN", "GMGSPKL", "GMGFINE", "GMGCAMP"})


def everyday_ids() -> frozenset[str]:
    """The mugs that are everyday mugs and good gifts too: filed at Gifts and at Home."""
    return frozenset(r.product_id for r in SPEC.rows if r.code in EVERYDAY)
