"""The grocery row model: :class:`F`, :class:`Family` and the closed lists (:mod:`grocery_rows`)."""

# ruff: noqa: E501 -- one family's flavors read better on few lines than wrapped (data only).

from __future__ import annotations

from dataclasses import dataclass

#: The dietary labels a SKU may carry: one closed list (gen#296). Halal and Kosher are
#: certifications of a product line, drawn per product at :data:`CERTIFICATION`'s shares (gen#1131).
DIETARY: tuple[str, ...] = ("Vegan", "Vegetarian", "Gluten Free", "Dairy Free", "Nut Free", "Organic", "Halal", "Kosher")

#: The (Halal, Kosher) share, in percent, of the products of a category (``path[1:3]``) that hold
#: the certification (gen#1131). Every other category holds none. A variant keeps a certification
#: only if it passes the rules in ``grocery.dietary`` (no pork in either, no shellfish or meat with
#: milk in Kosher, no alcohol in Halal).
CERTIFICATION: dict[tuple[str, str], tuple[int, int]] = {
    ("Meat & Fish", "Fresh Meat"): (30, 15),
    ("Meat & Fish", "Packaged Meat"): (30, 15),
    ("Meat & Fish", "Fish"): (20, 25),
    ("Chilled", "Ready Meals"): (20, 10),
    ("Chilled", "Pizza"): (20, 10),
    ("Chocolate & Sweets", "Chocolate"): (25, 30),
    ("Chocolate & Sweets", "Sweets"): (25, 30),
}

ALLERGENS = {"P": "Peanuts", "T": "Tree Nuts", "M": "Milk", "G": "Gluten", "S": "Soy", "E": "Egg", "F": "Fish"}


@dataclass(frozen=True)
class F:
    """One flavor, scent or variety: its name, pack color and contained allergens.

    ``codes`` holds the allergens (upper case, :data:`ALLERGENS`) and the animal flags: ``x`` meat
    or fish, ``h`` honey, ``p`` pork and ``s`` shellfish; ``p`` and ``s`` each imply ``x``."""

    name: str
    hex: str
    codes: str = ""
    abv: float | None = None  # a beer's strength: an attribute, and in only some titles
    extras: tuple[tuple[str, str, str], ...] = ()  # more (key, name, value) attributes: grape, origin
    grade: str = ""  # this flavor's own nutrition grade, over the family's draw (a zero sugar cola)


@dataclass(frozen=True)
class Family:
    code: str
    path: tuple[str, ...]
    title: str  # "{line}" and, when a style carries one flavor, "{flavor}"
    product_type: str
    shape: str
    label: str
    storage: str
    grades: str  # the nutrition grades a style draws from
    price: float  # the first pack's price
    packs: tuple[str, ...]  # "100g", "4 x 35g", "1L", "6 pack"
    flavors: tuple[F, ...]
    brands: tuple[str, ...]
    weight: float  # share of the build's SKUs
    base: str = ""  # codes every flavor contains
    may: tuple[tuple[int, str], ...] = ((1, ""),)
    per_style: tuple[int, int] = (1, 1)  # flavors a style carries (min, max)
    axis: str = "flavor"  # or "scent" (a non-food), "variety" (fresh produce)
    department: str = "Food & Drink"
    params: tuple[tuple[str, str], ...] = ()
    noun: str = ""  # a non-food's description noun; "" keeps the overlap rows' own
    axis_name: str = ""  # the axis attribute's display name when it is not the capitalised key
    fits: str = ""  # a non-food's closing sentence, "{x}" the lower-cased axis value (else "Scented with")
    item_g: float = 0.0  # a per-item fruit's typical weight of one item, g: prices a weight pack beside count packs
    depth: bool = False  # built after the core families from its own stream (see ``grocery.build``)
    children: tuple[tuple[str, str], ...] = ()  # (flavor, child of ``path``) when a style sits in one
    # A one-brand family's own range words (#1380): its styles take them, outside every name deal and
    # every budget's total, and every title leads with the brand, so adding one moves nothing else.
    models: tuple[str, ...] = ()

    # The products a build of ``grocery.TARGET`` SKUs or more holds, set by the family itself (#1517):
    # outside every budget's total too, so adding one moves nothing else.
    styles: int = 0
    # One-flavor styles take the flavors in turn, not by a draw, so each flavor is on the shelf (#1460).
    in_turn: bool = False
    # Text-match decoys (#1517): (query, range name, flavor). The range holds a word of the query that
    # the flavor and its recipe do not, so a filter on the true fields drops the product.
    decoys: tuple[tuple[str, str, str], ...] = ()

    @property
    def brand_range(self) -> bool:
        """Whether the brand is its own range (``models`` names it, #1462): each flavor is one
        product, "Goga Cola Cherry", with no range word, no draw and never an Organic twin."""
        return bool(self.models) and self.models == self.brands

    @property
    def food(self) -> bool:
        return self.department == "Food & Drink"

    def path_of(self, flavors: list[F]) -> tuple[str, ...]:
        """A style's category: ``path``, then its first flavor's child when the family names one for
        it. A flavor it names none for stays in ``path`` (VEG's Sweet Peppers alone move, #1512)."""
        child = dict(self.children).get(flavors[0].name)
        return (*self.path, child) if child else self.path

    def kin(self, flavor: F) -> tuple[F, ...]:
        """The flavors that share ``flavor``'s child: what one style of the family draws from
        (gen#298), so a milk bar range carries no white bar."""
        child = dict(self.children)
        return tuple(f for f in self.flavors if child[f.name] == child[flavor.name])
