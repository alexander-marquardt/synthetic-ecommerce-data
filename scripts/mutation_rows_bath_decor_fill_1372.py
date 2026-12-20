"""Mutation rows for the bathroom, decor, bench and vanity light redraw (gen#1372, second round).

Each row changes one measure of the redraw (how far a tap reaches, how wide a canister is, where a
basin, a shade or a seat is drawn) or drops a ground shadow, and names the test that must go red.
A row is ``(name, file, old, new, tests, property)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_bath_decor_fill_1372.py"

ROWS: list[tuple[str, str, str, str, str, str]] = [
    (
        "a tap's spout is short",
        "kit_bath_kitchen.py",
        "TAP_REACH = 150.0",
        "TAP_REACH = 110.0",
        f"{_T}::test_only_a_waterfall_spout_pours_water_and_it_ends_in_the_basin",
        "a waterfall spout pours into the middle of the basin",
    ),
    (
        "a lone canister is as narrow as one of two",
        "kit_bath_kitchen.py",
        "CANISTER_W = {1: 216.0,",
        "CANISTER_W = {1: 160.0,",
        f"{_T}::test_canisters_stand_in_a_row_tallest_first_and_fewer_are_drawn_wider",
        "fewer canisters are each drawn wider",
    ),
    (
        "a wall vanity hangs as low as one on legs",
        "kit_bath_kitchen.py",
        '"wall": 146.0}',
        '"wall": 166.0}',
        f"{_T}::test_one_basin_is_drawn_wider_than_each_of_two_and_a_wall_vanity_hangs_higher",
        "a wall vanity hangs higher than one on legs",
    ),
    (
        "a bathroom tower is short",
        "kit_bath_kitchen.py",
        '"tower": (80.0, 204.0, 48.0,',
        '"tower": (80.0, 204.0, 88.0,',
        f"{_T}::test_a_bathroom_units_shelves_share_what_its_cabinet_leaves",
        "a tower's shelves share its full height",
    ),
    (
        "a canister row has no ground shadow",
        "kit_bath_kitchen.py",
        "[ground_shadow.ellipse(200, FLOOR - 4, (n * cw + (n - 1) * gap) / 2 + 6, 10)]",
        "[]",
        f"{_T}::test_every_form_fills_half_the_product_area_and_only_a_standing_one_has_a_ground_shadow[canister]",
        "a canister stands on a ground shadow",
    ),
    (
        "the pieces of a set do not overlap",
        "kit_decor_pieces.py",
        "OVERLAP = 0.25",
        "OVERLAP = 0.0",
        f"{_T}::test_each_next_piece_of_a_set_is_smaller_and_stands_a_quarter_in_front_of_the_last",
        "each next piece stands a quarter in front of the last",
    ),
    (
        "a sphere on a plinth is as large as one without",
        "kit_decor_pieces.py",
        '"plinth": 96.0}',
        '"plinth": 132.0}',
        f"{_T}::test_a_statue_on_a_plinth_is_smaller_and_stands_on_the_plinths_top",
        "a statue on a plinth is smaller",
    ),
    (
        "a tree's pot is as wide as an arrangement's",
        "kit_decor_pieces.py",
        '"tree": (264.0, 156.0)',
        '"tree": (264.0, 190.0)',
        f"{_T}::test_a_potted_floral_stands_in_its_pot_under_its_flowers",
        "a tree stands in a narrower pot",
    ),
    (
        "a wall fountain's top basin is too high",
        "kit_decor_pieces.py",
        "(200, 134, 74, 28)",
        "(200, 104, 74, 28)",
        f"{_T}::test_a_fountains_water_falls_from_each_basin_into_the_next",
        "a fountain's basins stand in their places, each over the next",
    ),
    (
        "a vanity light aimed up hangs high",
        "kit_home_variants.py",
        'PLATE_Y = {"up": 198.0,',
        'PLATE_Y = {"up": 158.0,',
        f"{_T}::test_a_shade_aimed_up_opens_above_the_plate_and_one_aimed_down_below_it",
        "a shade aimed up has room to open above its plate",
    ),
    (
        "a bench with a back has its seat too high",
        "kit_home_variants.py",
        '"yes": (176.0, 244.0, 284.0)',
        '"yes": (176.0, 244.0, 264.0)',
        f"{_T}::test_a_bench_with_a_back_has_a_lower_seat_and_so_lower_baskets",
        "a bench with a back has a lower seat",
    ),
    (
        "a bench has no ground shadow",
        "kit_home_variants.py",
        "[ground_shadow.ellipse(200, FLOOR, near, 8)]",
        "[]",
        f"{_T}::test_every_form_fills_half_the_product_area_and_only_a_standing_one_has_a_ground_shadow[bench]",
        "a bench stands on a ground shadow",
    ),
]

# Found by ``mutation_row.discover``: the prefix of the rows' names and the rows in one shape.
PREFIX = "bath decor fill"


def rows() -> list[Row]:
    return [Row(*r, "src/synthetic_ecommerce_data/domains/retail") for r in ROWS]
