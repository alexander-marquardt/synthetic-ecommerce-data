# Automotive: tires, wheels, car parts and trailer parts (gen#1450, slice 3, first group)

In a sample of 2,400 US shopper queries, car, trailer and motorcycle parts were the third most
asked-for group of products the catalog did not hold (25 queries). This cut adds four types to
[the Automotive department](../retail-automotive.md). The slice before it is
[cameras and camera accessories](cameras-1450.md).

| Type | Spec | Leaves | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Tire | `type_specs/tire.py` | `Tires & Wheels > Tires` | `kit_vehicle_parts.vehicle_tire` | `tire_type` (6) |
| Car Wheel | `type_specs/car_wheel.py` | `Tires & Wheels > Car Wheels` | `car_wheel` | `wheel_style` (5) |
| Car Part | `type_specs/car_part.py` | `Car Parts > Alternators`, `Radiators`, `Brake Pads`, `Shock Absorbers`, `Headlight Bulbs` | `alternator`, `radiator`, `brake_pads`, `shock_absorber`, `headlight_bulb` | `alternator_style`, `radiator_style`, `brake_pad_fit` (3 each), `shock_style` (4), `bulb_technology` (3) |
| Trailer Part | `type_specs/trailer_part.py` | `Trailer Parts > Trailer Wiring Harnesses`, `Trailer Roof Vents` | `trailer_harness`, `trailer_roof_vent` | `trailer_connector`, `vent_style` (3 each) |

Motorcycle tires, radiators, brake pads and shock absorbers are in the same leaves as the car ones.
The brands are the department's own invented ones.

The types are not derivable: a style is the whole drawing, so there is one row for each and no two
styles share a picture. The paths and the row helper are in `vehicle_parts_rows.py`.

## Sizes and colors

A tire has a SKU per `tire_size` ("205/55R16") and a wheel a SKU per color and
`wheel_diameter_in`. Both are fits, not sizes (`size_axes.NOT_SIZES`), so a style's SKUs share one
drawing. Every other part has one size.

A wheel and a shock absorber are sold by color, and each offers the six main colors (gen#275)
across its styles. The other parts are `colorless`: no shopper picks an alternator or a tire by its
color, so each is drawn in what it is made of.

## Attributes no picture shows

A tire, a radiator and a shock absorber carry `vehicle_type`. A wheel and a radiator carry
`material`, an alternator `output_current`, brake pads `pad_material`, a headlight bulb
`bulb_base`, a wiring harness `cable_length` and a roof vent `roof_opening`.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Snow Chain Kit with All-Season Tire"). The class 6 one has a range name that
holds a query word ("Mud River Performance Summer Tire").
A decoy that copies a style's row takes another brand, so the two do not share a picture
(`tests/test_picture_sharing_1023.py`).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. Every style fills at least half of its picture; the lowest is the xenon bulb, at 53%.

Brake pads, shock absorbers and headlight bulbs are sold in sets, and the drawing shows the whole
set: its `count` param is the count in the title (4 for "Rear Brake Pads, Set of 4", else 2). The
pack layout (`pack_copies.self_drawn`) therefore adds no copies and prints no count.

`tests/test_retail_vehicle_parts_1450.py` holds the leaves, the drawings, the count on each
sheet, the fill, the colors and the decoys.

## Remaining

Slice 3 of gen#1450 still holds 10 groups (ranks 4 and 6 to 14 of the issue's list), one pull
request each, and the repeated count over the 2,400 queries.
