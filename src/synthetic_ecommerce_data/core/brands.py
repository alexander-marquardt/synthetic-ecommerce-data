"""The brand book: every manufacturer the catalog sells, what it makes, how big
it is, how its drawings look and how its copy reads.

ONE table, so a brand's name, product range, market share, house style and
voice cannot drift apart across modules. Every name is INVENTED, and every one
of the 45 was checked against real companies and trademarks before it went in
(the method and the per-name result are in the README, "Brands"). A name that
turned up a real company of any kind, in any industry, was replaced: the review
of the first book found twelve, and the re-check twelve more.

Why a long tail. A marketplace carries a few broad-line houses that make
something in every family and many small makers that make one or two
families. Ten brands that each made all sixteen types put ~10,000 SKUs under
every brand at 100K, which no real catalog looks like. The weights below give
the largest brand well under a tenth of the catalog and the smallest a few
hundred SKUs; ``tests/test_catalog_brands_voice.py`` pins both ends.

Some names contain an ordinary English word on purpose ("Iron Heron", "Lantern
Rock", "Stone Wicket", "Tin Kestrel", "Lark & Lathe", "Tall Mast", "Salt Meadow
Works", "Wendlow Tool", "Quillon Carbide", "Tessaly Cutters", ...): a brand
filter has to tell the brand from the word, and a catalog with no such name
never exercises that.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from synthetic_ecommerce_data.core import domain

#: The product families a brand can make, as a domain's ``brand_families`` names them.
#: ``material`` (metal bar stock, #830) came last: a family added later goes at the end,
#: and :func:`.voice.voice_for` draws its qualifier after every other draw of a brand's
#: voice, so no older family's title moves.
FAMILIES: tuple[str, ...] = (
    "cutting_tool",
    "fastener",
    "abrasive",
    "hand_tool",
    "motion",
    "material",
)
#: The families the brand book had before #830: their voice draws come first, in this order.
FIRST_FAMILIES: tuple[str, ...] = FAMILIES[:5]
ALL = frozenset(FAMILIES)

#: Outline inks. Twelve hues dark enough to read as line work at thumbnail
#: size, pairwise far enough apart that an antialiased stroke in one never
#: passes through another (``geometry.palette.MIN_INK_SEPARATION``). The first
#: ten are the original ten brands' inks, unchanged.
INKS: tuple[str, ...] = (
    "#1f6fb0",
    "#7a4a12",
    "#c0392b",
    "#1e7a3c",
    "#7a2fa8",
    "#0a6b6b",
    "#4d6b00",
    "#b0227a",
    "#1b2a6b",
    "#a85a00",
    "#3a3a3a",
    "#6a1b4d",
)

#: The frame treatments of a sheet. Distinct at a 180px thumbnail: nothing, a
#: square rule, a rounded border, or four corner marks.
FRAMES: tuple[str, ...] = ("none", "rule", "rounded", "corners")

#: Frames no brand in the book uses yet (#55): a rule with chamfered corners, the
#: third corner treatment beside the square rule and the rounded border.
#: Kept apart from :data:`FRAMES` so the four in use stay the four the book spans.
EXTRA_FRAMES: tuple[str, ...] = ("chamfer",)
ALL_FRAMES: tuple[str, ...] = FRAMES + EXTRA_FRAMES

#: THE TEXT-FREE STYLE LEVERS (#55). Each is an index a brand declares; index 0
#: is the look every brand drew before the levers existed, so a brand that
#: names none draws byte for byte as it did.
#:
#: Outline weight, in sheet units: the 2.3 floor (``sheet.MIN_STROKE``) and two
#: weights above it. 3.0 and 3.7 are 0.4 px apart at the 180 px tile.
WEIGHTS: tuple[float, ...] = (2.3, 3.0, 3.7)
#: Line style of the interior lines (flutes, threads, centre lines), as an SVG
#: dash array: solid, dashed, and a long-short chain.
DASHES: tuple[str, ...] = ("", "3 2", "6 2 1 2")
#: Inset of the frame from the sheet edge. 6 is the original; a brand may sit
#: closer, never further in: the handle-less lens (``sheet.LENS_MARGIN``) and
#: the plate clear a frame drawn at 6 and no deeper.
MARGINS: tuple[float, ...] = (6.0, 3.0)

#: Qualifiers a product NAME or title may carry before the item, by family.
#: NON-FACTUAL on purpose: none names a material, finish, dimension, grade,
#: rating, standard, process or compatibility, because anything factual
#: needs a field on the record to back it. ("Heavy" is out for a second
#: reason: a heavy hex nut is a different product from the ones made here.)
PRODUCT_WORDS: dict[str, tuple[str, ...]] = {
    # Not "General Purpose" here: end mills publish it as a VALUE of
    # "Material Grade - Machining", so a title saying it could contradict one.
    "cutting_tool": ("Shop", "Industrial", "Workshop"),
    "fastener": ("General Purpose", "Industrial", "Shop"),
    "abrasive": ("General Purpose", "Industrial", "Shop"),
    "hand_tool": ("General Purpose", "Professional", "Workshop"),
    "motion": ("General Purpose", "Industrial", "Replacement"),
    # Not "Replacement": bar stock is cut and machined, not swapped in.
    "material": ("General Purpose", "Industrial", "Shop"),
}

#: Range names a brand may give a product line: ordinary words, none a value
#: any attribute publishes.
RANGE_WORDS: tuple[str, ...] = (
    "Select",
    "Pro",
    "Shop",
    "Classic",
    "Value",
    "Signature",
    "Workshop",
    "Prime",
    "Core",
    "Elite",
)


@dataclass(frozen=True)
class Brand:
    name: str
    #: Three letters that open this brand's product ids; unique across the book.
    code: str
    #: Relative share of the lines of a type this brand makes.
    weight: float
    families: frozenset[str]
    #: House style: an index into ``INKS`` and ``FRAMES``. The PAIR is unique.
    ink: int
    frame: int
    #: Title voice, fixed per brand (a brand's catalog section reads
    #: uniformly) and chosen among census-observed variants only: whether the
    #: brand's name opens every title, and descriptive or terse (terse
    #: abbreviates: "HSS", "SGL"). The rest of the voice is :mod:`.voice`.
    brand_first: bool = False
    descriptive: bool = True
    #: Price tier (:data:`.price.TIER_FACTORS`): a few value brands, a few
    #: premium makers, the rest standard. It holds in every family the brand
    #: makes, and it is no field on the record: it shows through price.
    tier: str = "standard"
    #: The text-free levers (#55): indexes into ``WEIGHTS`` (``outline``), ``DASHES``
    #: and ``MARGINS``; 0 is the original look. No brand tints the paper or textures
    #: it (#849): every drawing sits on ``drawing.product_look.PAPER``.
    outline: int = 0
    dash: int = 0
    margin: int = 0

    def makes(self, type_key: str) -> bool:
        return domain.brand_family(type_key) in self.families


def _b(name, code, weight, families, ink, frame, brand_first, descriptive):
    return Brand(
        name,
        code,
        weight,
        frozenset(families),
        ink,
        frame,
        brand_first,
        descriptive,
        "economy" if name in ECONOMY else "premium" if name in PREMIUM else "standard",
    )


#: The value brands and the premium makers (#52); every other brand is
#: standard. Every family has two or three economy makers and one or two
#: premium ones; on one type a brand may take another tier
#: (:data:`TIER_EXCEPTIONS`).
ECONOMY = frozenset(
    {"Tervasko", "Morvennick", "Salt Meadow Works", "Harnell", "Stone Wicket", "Wendlow Tool"}
)
PREMIUM = frozenset(
    {
        "Quillon Carbide",
        "Varrick Precision",
        "Cobbet & Pryce",
        "Grisenne",
        "Ashcombe Forge",
        "Quennick",
    }
)

#: A brand whose tier differs on one type from its family tier, and why.
#: Tervasko, the all-family value label, is economy everywhere but bearings:
#: it makes 30 of the 40 bearing specs two or more brands share, where the
#: census finds its distributor's house label on 10 of 49. As an economy
#: label on three specs in four it alone spreads one spec's brands 1.88x
#: apart at the census bearing tiers and no other noise, against the census
#: 1.38 (measured on the default build, #58).
#:
#: The depressed-center wheel has one economy maker, Tervasko. Its census
#: economy figure (0.5387) is the distributor's house label, found on 4 of 12
#: shared specs; with Salt Meadow Works and Stone Wicket economy as well, the
#: row's sampled brands met an economy maker on 49% of the default build's
#: specs and 62% of the 100K build's, and the same-spec brand spread rose to
#: 1.69 and 1.74 against a band top of 1.71 (#80).
TIER_EXCEPTIONS: dict[tuple[str, str], str] = {
    ("Tervasko", "bearing_radial_ball"): "standard",
    ("Salt Meadow Works", "wheel_depressed_center"): "standard",
    ("Stone Wicket", "wheel_depressed_center"): "standard",
}


C, F, A, H, M = "cutting_tool", "fastener", "abrasive", "hand_tool", "motion"
#: Metal bar stock (#830). Its pool is its own, not the fastener pool: screw makers rarely
#: sell bar stock. Ten makers already in the book carry it: the three broad-line houses,
#: four multi-family metal houses, a bearing maker (a bearing house sells precision
#: shafting), a forge and a works. No fastener specialist makes it. Economy: Tervasko and
#: Salt Meadow Works, the book's smallest maker, which sat at the 0.3% floor of the 100K
#: build and would fall under it as the catalog grows; premium: Ashcombe Forge and
#: Quennick. No new name was added: each would need the README's real-company check, and
#: on one type it would fall under that floor.
S = "material"

#: The brand book. ``brand_first`` and ``descriptive`` are set so the
#: catalog-wide shares stay where the single draw put them before brands had
#: voices -- about 0.35 of titles open with the brand, and the census's
#: 0.6835 descriptive share (``GeneratorConfig.title_descriptive_share``) --
#: measured on the 100K build and reported in the README.
#:
#: The first ten keep their names, inks and frames (a brand's
#: frame was its position modulo four), so their drawings look as they did.
BRAND_BOOK: tuple[Brand, ...] = (
    _b("Dravenholt", "DRV", 1.3, ALL, 0, 0, True, True),
    _b("Hollisdane", "HOL", 2.2, (C, H), 1, 1, False, False),
    _b("Varnstrom", "VST", 2.0, (F, A, S), 2, 2, False, True),
    _b("Druvanholm", "DRU", 2.0, (F,), 3, 3, True, False),
    _b("Estrimore", "EST", 2.0, (C,), 4, 0, False, True),
    _b("Iron Heron", "IRH", 1.8, (C, A, S), 5, 1, True, True),
    _b("Kessingmoor", "KES", 1.1, ALL, 6, 2, False, True),
    _b("Ingleward", "ING", 1.6, (H, F), 7, 3, False, True),
    _b("Tervasko", "TER", 1.0, ALL, 8, 0, False, False),
    _b("Vellinhorst", "VLH", 1.6, (M, F, S), 9, 1, False, True),
    # Cutting-tool specialists.
    _b("Quillon Carbide", "QUI", 1.4, (C,), 10, 0, True, True),
    _b("Tessaly Cutters", "TES", 1.1, (C,), 11, 1, False, False),
    _b("Orrinford", "ORR", 0.9, (C,), 0, 1, True, True),
    _b("Kaldermark", "KAL", 0.8, (C,), 1, 2, False, True),
    _b("Pellanor", "PEL", 0.6, (C,), 2, 3, True, False),
    _b("Wendlow Tool", "WEN", 0.5, (C,), 3, 0, True, False),
    _b("Varrick Precision", "VRK", 0.7, (C,), 4, 1, False, True),
    _b("Lark & Lathe", "LAR", 0.4, (C,), 5, 2, True, True),
    # Fastener specialists.
    _b("Rivenhall", "RIV", 1.5, (F,), 6, 3, False, True),
    _b("Caddernook", "CAD", 1.2, (F,), 7, 0, True, False),
    _b("Pellwarren", "PWR", 1.0, (F,), 8, 1, False, True),
    _b("Cobbet & Pryce", "COB", 0.8, (F,), 9, 2, True, True),
    _b("Lintmoor", "LIN", 0.7, (F,), 10, 3, False, True),
    _b("Morvennick", "MOV", 0.6, (F,), 11, 0, False, False),
    _b("Selvanock", "SEL", 0.5, (F,), 0, 2, True, True),
    _b("Tall Mast", "TAL", 0.4, (F,), 1, 3, True, False),
    # Abrasive specialists.
    _b("Grisenne", "GRI", 1.2, (A,), 2, 0, False, True),
    _b("Braddlestow", "BRD", 1.0, (A,), 3, 1, True, False),
    _b("Tannerby", "TAN", 0.7, (A,), 4, 2, False, False),
    _b("Brennavik", "BRN", 0.6, (A,), 5, 3, False, True),
    _b("Salt Meadow Works", "SAL", 0.4, (A, S), 6, 0, False, True),
    # Hand-tool specialists.
    _b("Ashcombe Forge", "ASH", 1.1, (H, S), 7, 1, True, True),
    _b("Pennock & Hale", "PEN", 0.9, (H,), 8, 2, False, True),
    _b("Brindlecote", "BRI", 0.7, (H,), 9, 3, True, False),
    _b("Ivenhoft", "IVH", 0.6, (H,), 10, 1, False, True),
    _b("Lantern Rock", "LAN", 0.4, (H,), 11, 2, True, True),
    # Bearing specialists.
    _b("Quarrenby", "QRB", 1.4, (M,), 0, 3, False, True),
    _b("Quennick", "QNK", 1.1, (M, S), 1, 0, True, True),
    _b("Lorcastle", "LOR", 0.9, (M,), 2, 1, False, False),
    _b("Spindlewick", "SPI", 0.7, (M,), 3, 2, True, False),
    _b("Tin Kestrel", "TKS", 0.5, (M,), 4, 3, False, True),
    _b("Harnell", "HAR", 0.4, (M,), 5, 0, True, False),
    # Two-and-three-family makers.
    _b("Quellmarsh", "QLM", 1.0, (F, H), 6, 1, False, True),
    _b("Crennick Works", "CRE", 0.9, (C, A, S), 7, 2, False, False),
    _b("Stone Wicket", "STW", 0.8, (F, H, A), 8, 3, False, True),
)

BRANDS: tuple[str, ...] = tuple(brand.name for brand in BRAND_BOOK)
BY_NAME: dict[str, Brand] = {brand.name: brand for brand in BRAND_BOOK}


def tier_of(brand: str, type_key: str) -> str:
    """``brand``'s price tier on ``type_key``: its family tier, unless
    :data:`TIER_EXCEPTIONS` names another."""
    return TIER_EXCEPTIONS.get((brand, type_key), BY_NAME[brand].tier)


def brands_for(type_key: str) -> tuple[Brand, ...]:
    """The brands that make ``type_key``, in book order."""
    family = domain.brand_family(type_key)  # one look-up, not one per brand (#790)
    return tuple(brand for brand in BRAND_BOOK if family in brand.families)


def pick_brand(
    rng: random.Random, type_key: str, exhausted: set[tuple[str, str]] | frozenset = frozenset()
) -> str:
    """One brand for a new product of ``type_key``, by market weight.

    A brand whose spec space for the type is spent (``exhausted``) is not
    offered again; if every maker of the type is spent, all are offered.
    """
    candidates = tuple(b for b in brands_for(type_key) if (type_key, b.name) not in exhausted)
    candidates = candidates or brands_for(type_key)
    return rng.choices(candidates, weights=[b.weight for b in candidates], k=1)[0].name


def ink_of(brand: str) -> str:
    return INKS[BY_NAME[brand].ink]


def frame_of(brand: str) -> str:
    return ALL_FRAMES[BY_NAME[brand].frame]


def levers_of(brand: str) -> tuple[float, str, float]:
    """``brand``'s (outline weight, dash array, frame margin), resolved."""
    book = BY_NAME[brand]
    return WEIGHTS[book.outline], DASHES[book.dash], MARGINS[book.margin]
