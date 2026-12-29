# Electronics: cameras and camera accessories (gen#1450, slice 2)

In a sample of 2,400 US shopper queries, cameras and camera accessories were the second most
asked-for group of products the catalog did not hold (29 queries). Slice 2 adds three types under
`Electronics > Cameras`. Slice 1 is [costumes and dress-up](costumes-1450.md).

| Type | Spec | Leaves | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Camera | `type_specs/camera.py` | `Digital Cameras`, `Action Cameras`, `Instant Cameras` | `kit_cameras.camera` | `camera_style` (8) |
| Camera Lens | `type_specs/camera_lens.py` | `Camera Lenses` | `kit_cameras.camera_lens` | `lens_style` (6) |
| Camera Accessory | `type_specs/camera_accessory.py` | `Camera Accessories > Studio Flashes`, `Smartphone Video Kits`, `Follow Focus Units` | `kit_cameras.studio_flash`, `phone_video_kit`, `follow_focus` | `flash_head`, `video_kit_style`, `follow_focus_style` (4 each) |

Each product has one size and a SKU per color. Each type offers the six main colors (gen#275)
across its styles. The brands are the department's own invented ones. Webcams and doorbell cameras
stay where they are, under `Computers` and `Smart Home`.

The types are not derivable: a style is the whole drawing, so there is one row for each and no two
styles share a picture. The paths and the row helpers are in `cameras_rows.py`.

## Attributes no picture shows

A camera carries `camera_feature` and, unless it prints on film, `photo_resolution` ("24 MP"). A
lens carries `focal_length` ("85 mm") or, on a zoom, `zoom_range` ("24-70 mm"), and `max_aperture` ("f/2.8"). A studio flash carries
`flash_energy` ("300 Ws"), a video kit `kit_contents`, and a follow focus unit `rod_size`.
`focal_length` and `rod_size` are published as a number with the unit in the unit field
(`attribute_cleanup.UNIT_IN_VALUE`). A range is not one number, so `zoom_range` stays as written.

## One model word of the cleaning brands changed

A word that any row's text uses is withheld from the model names of every department
(`line_grammar.text_words`). "Follow Focus Unit" uses "focus", which led some cleaning products'
names. Without a replacement, the words after it would move up and 73 products would change. The
cleaning family now holds "Exact" in that place, so only the products named "Focus" change.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that names a color its fields do
not hold ("Red Strap Waterproof Digital Camera" in black). The class 6 one has a range name that
holds a color word ("Blue Hour Retro Digital Camera" in white).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. Glass, metal and screens keep their own colors and the body takes the record's. Every
style fills at least half of its picture.

`tests/test_retail_cameras_1450.py` holds the leaves, the drawings, the fill, the colors and the
decoys.

## Remaining

Slice 3 of gen#1450 is the other 11 groups, one pull request each, and the repeated query count. Its
first group is [car, trailer and motorcycle parts](vehicle-parts-1450.md).
