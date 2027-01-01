# Automotive: seat organizers, coasters, stickers, lens tape, dent kits, glass repellent and motorcycle covers (gen#1450, slice 3)

In a sample of 2,400 US shopper queries, car accessories and care were the eleventh most asked-for
group of products the catalog did not hold. This cut adds seven types under `Automotive`, beside
the department's [car care, interior and electrics](../retail-automotive.md) and its
[car, trailer and motorcycle parts](vehicle-parts-1450.md).

| Type | Spec | Path | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Car Seat Organizer | `type_specs/car_seat_organizer.py` | `Automotive > Interior > Car Seat Organizers` | `kit_car_accessories.seat_organizer` | `style` (4) |
| Cup Holder Coaster | `type_specs/cup_holder_coaster.py` | `Automotive > Interior > Cup Holder Coasters` | `cup_holder_coaster` | `style` (3) |
| Car Sticker | `type_specs/car_sticker.py` | `Automotive > Exterior > Car Stickers` | `car_sticker` | `design` (3) |
| Tail Light Repair Tape | `type_specs/tail_light_repair_tape.py` | `Automotive > Exterior > Tail Light Repair Tape` | `tail_light_tape` | `form` (3) |
| Dent Repair Kit | `type_specs/dent_repair_kit.py` | `Automotive > Exterior > Dent Repair Kits` | `dent_repair_kit` | `kit_type` (3) |
| Windshield Water Repellent | `type_specs/windshield_water_repellent.py` | `Automotive > Car Care > Windshield Water Repellents` | `water_repellent` | `form` (3) |
| Motorcycle Cover | `type_specs/motorcycle_cover.py` | `Automotive > Motorcycle > Motorcycle Covers` | `motorcycle_cover` | `style` (3) |

`Exterior` and `Motorcycle` are new families of the department. Every brand is an invented
Automotive brand that already sells there. The types are not derivable: a style is the whole
drawing, so there is one row for each and no two styles share a picture. The paths, the colors and
the row helper are in `car_accessories_rows.py`.

## Sizes and colors

Every style has one size. Seat organizers, coasters, stickers and motorcycle covers are sold by
color, and each of those types offers the six main colors (gen#275) across its styles. Tail light
repair tape is sold in the colors of the lens it mends, red, amber, clear and smoked grey, and is
listed in `main_colors.EXCEPTIONS`. A dent repair kit and a windshield water repellent are
`colorless`: no shopper picks one by the color of its case or its bottle.

## Attributes no picture shows

Seat organizers, coasters, stickers, tape and motorcycle covers carry `material`; coasters and
covers carry `fits`, stickers `finish`, dent kits `dent_size`, and repellents `protection_lasts`
and, for a bottle, its capacity.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Magnetic Lid Suction Cup Dent Repair Kit"). The class 6 one has a range name that
holds a query word ("Orange Grove Outdoor Motorcycle Cover", sold in black). A decoy takes another
brand than the row it copies, so the two do not share a picture.

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. An organizer, a coaster, a sticker and a cover take the record's color; a dent kit's case
and a repellent's bottle take the row's plain color. The tools in a kit, the tablet and the bottle
in an organizer, the squeegee with the tape and the wheels under a cover keep their own colors.
Every style and decoy fills at least half of its picture in every color.

`tests/test_retail_car_accessories_1450.py` holds the leaves, the drawings, the fill, the colors and
the decoys.
