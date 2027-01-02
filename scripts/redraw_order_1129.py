"""The redraw order of the product pictures, from the fill sweep and the demo's top 12 (gen#1129).

    uv run python scripts/picture_fill_1129.py --out .agent/fill-1129
    uv run python scripts/redraw_order_1129.py --rows .agent/fill-1129/rows.json

A product type is in the order when it is in scope and its picture fills less than gen#1111's
floor (``FLOOR``, half the product area). A type drawn to scale is out of scope and never in it,
nor is one whose stored picture style is ``technical`` (gen#1516).
The groups come in three tiers: the redraws the maintainer named, with their own issues
(``NAMED``); the retail groups, by the slots their types fill in the top 12 of the R&I demo's seed
queries (``tests/data/seed_top12_1129.json``), then by worst median area; and the realistic
industrial groups, in the same way. It changes no drawing:
docs/retail-prototype/picture-fill-1129.md.
"""

from __future__ import annotations

import argparse
import collections
import json
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

from synthetic_ecommerce_data import picture_styles

HITS = Path(__file__).resolve().parents[1] / "tests" / "data" / "seed_top12_1129.json"
#: gen#1111's fill test: a picture under this share of the product area needs a redraw.
FLOOR = 0.50
NAMED_TIER, RETAIL_TIER, INDUSTRIAL_TIER = 1, 2, 3


@dataclass(frozen=True)
class Group:
    """The kits one redraw issue covers. A kit may be ``kit:shape`` (one shape of a kit that
    holds several kinds), which wins over the group of the whole kit; ``types`` claims a product
    type wherever it is drawn."""

    title: str
    kits: tuple[str, ...]
    issue: int = 0  # 0: not filed yet
    tier: int = RETAIL_TIER
    types: tuple[str, ...] = ()


#: The redraws the maintainer named (2026-11-21), in the order the issue lists them.
NAMED = (
    Group("Loose fruit and vegetables", ("kit_produce",), 1111, NAMED_TIER),
    Group("Chocolate", ("kit_chocolate",), 1125, NAMED_TIER),
    Group("Bread", ("kit_bread",), 1126, NAMED_TIER),
    Group(
        "Wine, beer and soft drinks",
        ("kit_drinks", "kit_beer", "kit_soft_drinks"),
        1127,
        NAMED_TIER,
        (
            "Wine",
            "Champagne",
            "Fortified Wine",
            "Beer",
            "Cider",
            "Perry",
            "Soft Drink",
            "Root Beer",
            "Ginger Beer",
        ),
    ),
    Group("Milk and yoghurt", ("kit_dairy",), 1128, NAMED_TIER),
)

APPAREL = ("kit:tshirt", "kit:dress", "kit:blouse")
#: One redraw issue each. ``kit_bags`` (gen#1187), ``kit_sewing_tools`` (gen#1184),
#: ``kit_household_appliances`` (gen#1177), ``kit_flowers`` (gen#1170) and ``kit_pliers`` (gen#1233)
#: are named ahead of the open pull requests that add them, so those PRs stay green.
GROUPS = (
    Group("Shoes and boots", ("kit_footwear",), 1190),
    Group(
        "Dresses, tops, jeans and trousers",
        (*APPAREL, "kit_garments", "kit_lowerbody", "mens_pants"),
        1189,
    ),
    Group("Sweatshirts, pyjamas, sheets, mugs and aprons", ("kit_surfaces",), 1193),
    Group("Underwear and swimwear", ("kit:bra", "kit_underwear", "kit_textured_swimwear"), 1200),
    Group(
        "Coats, suits and school uniform",
        ("kit:coat", "kit_coats", "kit_outerwear", "kit_suits", "kit_suit_sets", "kit_school"),
        1204,
    ),
    Group(
        "Accessories, jewellery and luggage",
        (
            "kit_accessories",
            "kit_jewellery",
            "belt",
            "gloves",
            "hat_cap",
            "scarf",
            "wallet",
            "sunglasses",
            "kit_luggage",
            "kit_bags",
            "kit_bags_carry",
            "card_holder",
        ),
        1198,
    ),
    Group("Baby clothes and baby gear", ("kit_baby", "kit_baby_gear"), 1203),
    Group(
        "Beauty, hair, grooming and health",
        (
            "kit_beauty",
            "kit_beauty_cotton",
            "kit_bath_shave",
            "kit_skin",
            "kit_grooming",
            "kit_hair",
            "kit_health",
            "kit_health_care",
            "kit_health_feminine",
        ),
        1207,
    ),
    Group("Bottles and jars (the shared packs)", ("kit_packs",), 1196),
    Group(
        "Grocery packs, cakes and trays",
        (
            "kit:tin",
            "kit:tub",
            "kit:carton",
            "kit:tray",
            "kit:box",
            "kit:box_wide",
            "kit:cake",
            "kit:crisps_bag",
            "kit_grocery",
            "kit_biscuits",
            "kit_punnet",
            "kit_baking:brownie_mix",
            "kit_dairy:yogurt",
        ),
        1195,
    ),
    Group(
        "Cleaning and paper goods",
        ("kit_cleaning", "kit_cleaning_care", "kit_paper", "kit_bags_wrap"),
        1213,
    ),
    Group(
        "Bedding, towels, soft furnishings, lipstick and eyeliner",
        ("kit_home", "kit_softfurn", "kit_bedding_storage"),
        1191,
    ),
    Group("Furniture and sofas", ("kit_furniture", "kit_seating", "kit_storage_furniture"), 1214),
    Group(
        "Beds, plants, socks and the other kit_more shapes",
        ("kit_more", "kit_bouquets", "kit_earrings", "kit_festive_bakes", "kit_powders"),
        1192,
    ),
    Group(
        "Gifts, party goods, spray bottles and outfit sets",
        (
            "kit_round4",
            "kit_gifts",
            "kit_party",
            "kit_textured_party",
            "kit_textured_presents",
            "stickers",
            "kit_cleaning:squeeze_bottle",
        ),
        1194,
    ),
    Group("Picture motifs", ("kit_motifs", "kit_decor:ornament"), 1197),
    Group(
        "Tableware and kitchenware",
        ("kit_tableware", "kit_utensils", "kit_cups", "kit_household", "kit_baking:brownie_tin"),
        1208,
    ),
    Group(
        "Appliances",
        (
            "kit_kitchen_appliances",
            "kit_appliances",
            "kit_large_appliances",
            "kit_household_appliances",
        ),
        1211,
    ),
    Group(
        "Electronics and office",
        (
            "kit_electronics",
            "kit_audio",
            "kit_gadgets",
            "kit_gaming",
            "kit_printers",
            "kit_smart_home",
            "kit_office",
        ),
        1210,
    ),
    Group(
        "Garden and patio",
        (
            "kit_garden",
            "kit_garden_care",
            "kit_garden_yard",
            "kit_patio",
            "kit_outdoor",
            "kit_flowers",
        ),
        1201,
    ),
    Group(
        "Sports and outdoors",
        (
            "kit_sports",
            "kit_sports_lit",
            "kit_fitness_team",
            "kit_fishing_golf",
            "kit_cycling",
            "kit_outdoor_winter",
        ),
        1202,
    ),
    Group(
        "Car care and car accessories",
        ("kit_automotive", "kit_automotive_electrics", "kit_automotive_interior"),
        1206,
    ),
    Group("Pets", ("kit_pet_care", "kit_pet_gear", "kit_pets"), 1199),
    Group(
        "Toys",
        (
            "kit_toys",
            "kit_toys_craft",
            "kit_toys_learning",
            "kit_toys_play",
            "kit_toys_figures",
            "kit_toys_games",
            "kit_toys_role_play",
            "kit_toy_word_decoys",
        ),
        1209,
    ),
    Group("Lighting and decor", ("kit_lighting", "kit_decor"), 1205),
    Group(
        "Household goods and sewing",
        ("kit_goods", "kit_plain_goods", "kit_sewing", "kit_sewing_tools", "kit_sewing_notions"),
        1212,
    ),
    Group(
        "Drills, hammers, tool sets and ladders",
        (
            "kit_drills",
            "kit_pliers",
            "industrial/case_figures",
            "industrial/figures",
            "industrial/hammer_figures",
            "industrial/household_tool_sets",
            "industrial/picture_hangers",
        ),
        1215,
        INDUSTRIAL_TIER,
    ),
    Group(
        "Safety glasses and cut-resistant gloves",
        ("industrial/safety_glasses", "industrial/cut_resistant_gloves"),
        1217,
        INDUSTRIAL_TIER,
    ),
    Group(
        "Industrial breadth types (storage, workwear, hand tools, vises and the rest)",
        ("industrial/breadth_shapes", "industrial/kit_assortment"),
        1216,
        INDUSTRIAL_TIER,
    ),
    Group(
        "Jewellery, desks, meat alternatives, cushions and changing mats",
        (
            "kit_jewellery:anklet",
            "kit_jewellery:brooch",
            "kit_jewellery:charm",
            "kit_jewellery:jewellery_set",
            "kit_jewellery:kids_watch",
            "kit_jewellery:pendant",
            "kit_jewellery:watch_strap",
            "kit_home_furniture:desk",
            "kit_surfaces:cushion",
            "kit_baby:changing_mat",
        ),
        1418,
        types=("Meat Alternative",),
    ),
    # The texture redraws of gen#1516: flat ``realistic`` shapes that fill half the area already.
    Group(
        "Chests of drawers, drinks cabinets, wall art, tiles and cabinet handles",
        (
            "kit_furniture:chest_of_drawers",
            "kit_storage_furniture:bar_cabinet",
            "kit_decor_pieces:wall_art",
            "kit_bath_kitchen:tile",
            "kit_bath_kitchen:cabinet_pull",
        ),
        1546,
    ),
    Group(
        "Toilet paper, pads, cotton wool, false nails and eye patches",
        (
            "kit_paper:toilet_roll",
            "kit_health_feminine:sanitary_pad_pack",
            "kit_health_feminine:liner_pack",
            "kit_health_care:pad_pack",
            "kit_beauty_cotton:cotton_pad_pack",
            "kit_beauty_cotton:cotton_wool_bag",
            "kit_beauty:false_nails",
            "kit_beauty:eye_patches",
        ),
        1547,
    ),
    Group(
        "Books, notebooks, games, learning toys and craft kits",
        (
            "kit_books:book_cover",
            "kit_office:spiral_notebook",
            "kit_toys_learning:learning_toy",
            "kit_toys_learning:craft_tub",
            "kit_toys_craft:craft_kit",
            "kit_toys_games:board_game",
            "kit_toys_play:card_game",
            "kit_toys_games:jigsaw",
            "kit_toys_role_play:role_play",
            "kit_toy_word_decoys:gift_card",
        ),
        1548,
    ),
    Group(
        "Fridges, dishwashers, hobs, ovens and tablets",
        (
            "kit_large_appliances:fridge",
            "kit_large_appliances:dishwasher",
            "kit_cooking:hob",
            "kit_cooking:built_in_oven",
            "kit_cooking:range_cooker",
            "kit_electronics:tablet",
        ),
        1549,
    ),
    Group(
        "Sewing supplies, fabric, costumes, cable ties, drill bit sets and fridge magnets",
        (
            "kit_sewing_notions:sewing_pins",
            "kit_sewing_notions:sewing_needles",
            "kit_sewing_notions:embroidery_kit",
            "kit_sewing:fabric",
            "kit_costumes:costume",
            "kit_costumes:costume_mask",
            "kit_costumes:novelty_headband",
            "kit_costumes:fake_mustache",
            "kit_goods:cable_ties",
            "kit_drills:drill_bit_set",
            "kit_large_appliances:fridge_magnet",
        ),
        1550,
    ),
)

#: The retail shapes no fill redraw covers (a whole kit, or ``kit:shape``): they fill half the
#: product area already, no catalogue template draws them, or gen#1372 redrew their kit. A group
#: may still hold single shapes of such a kit.
#: tests/test_redraw_order_1129.py refuses a shape that is in no group and not here.
NO_REDRAW = {
    "kit_basic_clothing": "fills 50% or more",
    "kit_books": "fills 55% or more",
    "kit_device_cases": "fills 55% or more",
    "kit_cameras": "fills 54% or more",
    "kit_computer_parts": "fills 50% or more",
    "kit_costumes": "fills 50% or more",
    "kit_craft_supplies": "fills 50% or more",
    "kit_cooking": "fills 59% or more",
    "kit_desk_tools": "fills 50% or more",
    "kit_kitchen_serving": "fills 50% or more",
    "kit_car_accessories": "fills 50% or more",
    "kit_vehicle_parts": "fills 53% or more",
    "kit_lunch": "gen#1517 draws it new",
    "kit_cold_drinks": "gen#1517 draws it new",
    "kit_bakery_chilled": "gen#1517 draws it new",
    "kit_snack_gaps": "gen#1517 draws it new",
    "kit_snacks": "fills 50% or more",
    "kit:trainer": "no template draws it",
    "kit:sandal": "no template draws it",
    "kit:round_produce": "no template draws it",
    "kit_home_furniture": "gen#1372 redrew three of its types; the desk is in gen#1418",
    "kit_bath_kitchen": "gen#1372 redraws it",
    "kit_decor_pieces": "gen#1372 redraws it",
    "kit_home_variants": "gen#1372 redraws it",
}


def ungrouped(shapes: dict[str, str]) -> list[str]:
    """The shapes (name to kit) that no group and no ``NO_REDRAW`` line holds, as ``kit:shape``."""
    held = {k for g in (*NAMED, *GROUPS) for k in g.kits} | NO_REDRAW.keys()
    return sorted(f"{k}:{s}" for s, k in shapes.items() if not {k, f"{k}:{s}"} & held)


def group_of(
    row: dict, named: tuple[Group, ...] = NAMED, groups: tuple[Group, ...] = GROUPS
) -> Group:
    """The one group a type row belongs to; a row of no group raises, so no picture is dropped."""
    every = (*named, *groups)
    for g in every:
        if row["type"] in g.types:
            return g
    for held in (f"{row['kit']}:{row['shape']}", row["kit"]):
        for g in every:
            if held in g.kits:
                return g
    raise KeyError(f"no redraw group holds {row['kit']} {row['type']} ({row['shape']})")


def redraws(types: list[dict]) -> list[dict]:
    """The rows that need a redraw: in scope, under the fill floor, and not ``technical``."""
    styles = picture_styles.stored()
    technical = {t for t, s in styles.items() if s.style == "technical"}
    return [r for r in types if r["in_scope"] and r["area"] < FLOOR and r["type"] not in technical]


def slots(hits: dict) -> collections.Counter:
    """Top-12 slots per (product type, shape) over every seed query."""
    out: collections.Counter = collections.Counter()
    for rows in hits["queries"].values():
        for _domain, ptype, shape, n in rows:
            out[(ptype, shape)] += n
    return out


def order(
    types: list[dict],
    hits: dict,
    named: tuple[Group, ...] = NAMED,
    groups: tuple[Group, ...] = GROUPS,
) -> list[dict]:
    """One row per group with a type to redraw (and every named one), in redraw order."""
    filled = slots(hits)
    members: dict[Group, list[dict]] = collections.defaultdict(list)
    for r in redraws(types):
        members[group_of(r, named, groups)].append(r)
    rows = []
    for i, g in enumerate((*named, *groups)):
        rs = members.get(g, [])
        if not rs and g.tier != NAMED_TIER:
            continue
        rows.append(
            {
                "group": g,
                "types": rs,
                "slots": sum(filled[(r["type"], r["shape"])] for r in rs),
                "skus": sum(r["skus"] for r in rs),
                "area": statistics.median(r["area"] for r in rs) if rs else None,
                "named": i if g.tier == NAMED_TIER else 0,
            }
        )
    return sorted(
        rows,
        key=lambda r: (
            (r["group"].tier, r["named"])
            if r["group"].tier == NAMED_TIER
            else (r["group"].tier, -r["slots"], r["area"], r["group"].title)
        ),
    )


def _rounded(skus: int) -> int:
    """To the hundred from 1,000 up: an exact count in the doc can equal a figure the build
    measures, which tests/test_measured_figures.py refuses; it never reads a round one."""
    return round(skus, -2) if skus >= 1000 else skus


def order_table(rows: list[dict]) -> str:
    lines = [
        "| # | redraw | issue | kits | types under 50% | SKUs | median area % | top-12 slots |",
        "|" + "---|" * 8,
    ]
    for i, r in enumerate(rows, 1):
        g = r["group"]
        issue = f"gen#{g.issue}" if g.issue else "to file"
        area = "-" if r["area"] is None else f"{r['area']:.0%}"
        kits = ", ".join(f"`{k}`" for k in sorted({t["kit"] for t in r["types"]}) or g.kits)
        lines.append(
            f"| {i} | {g.title} | {issue} | {kits} | {len(r['types'])} | {_rounded(r['skus']):,} "
            f"| {area} | {r['slots']} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--rows", type=Path, required=True, help="the sweep's rows.json")
    parser.add_argument("--hits", type=Path, default=HITS, help="the recorded top 12")
    args = parser.parse_args(argv)
    types = json.loads(args.rows.read_text(encoding="utf-8"))["types"]
    hits = json.loads(args.hits.read_text(encoding="utf-8"))
    sys.stdout.write(order_table(order(types, hits)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
