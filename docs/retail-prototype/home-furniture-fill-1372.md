# Home and storage furniture that fills its picture (gen#1372)

gen#1372 redraws the 48 retail types that fill under half of the product area and that no
#1129 redraw issue named. Slice 1 redraws the bar stool, the office chair and the TV unit of
`kit_home_furniture`, and the shoe storage, the wall shelf and the storage cabinet of
`kit_storage_furniture`. Before it, all 2,779 SKUs of the six types painted under half of the
product area, a bar stool as little as 2%: they were flat front views, small on the sheet. The
second round redraws [ten bathroom, decor, bench and vanity light types](#bathroom-decor-bench-and-vanity-light).

**Each piece is drawn as it is sold**, as #1214 drew the rest of the furniture
([furniture-fill-1214](furniture-fill-1214.md)): from in front and a little above, each surface
lit from the left and shaded to the right over the record's own fill (`_lit`, `_dim`, `_front`).
A piece that stands on the floor stands on a `class="ground"` shadow (`ground_shadow.ellipse`),
which is not counted as fill. A wall shelf hangs on the wall, so it has none.

- **Bar stool** (`kit_home_furniture.bar_stool`): close up, as a dining chair is. Its seat's top
  shows (`_stool_top`, round or square), its legs splay to the floor, and a low or full back
  rises to the top of the product area (`STOOL_BACK_TOP`). A low back stops short of the seat on
  its posts; a full one runs down behind it.
- **Office chair** (`office_chair`): close up, as an upholstered dining chair is. A wide back with
  a mesh grid or a stitched seam (a high back carries a headrest), a deep seat, arms
  (`class="arm"`, only when it has them), on a five-star base of filled legs and castors or a
  cantilever sled.
- **TV unit** (`tv_stand`): seen as the sideboard is (`TV_UNIT`: 292 by 168 units, 40 deep). Its
  top and right side show, each door has a recessed panel, and the open bay holds its shelf
  boards. When every door is on the left, the bay sits at the right end. The count of doors and
  shelves is the same as before.
- **Storage cabinet** (`kit_storage_furniture.storage_cabinet`): a tall cabinet (`CABINET`), its
  top and side showing, files on its shelves, on a plinth.
- **Shoe storage** (`shoe_storage`): each tier's top shows, with a pair of shoes on it, between
  its two side frames. A bench has its cushioned seat on top.
- **Wall shelf** (`wall_shelf`): each board's top shows, with books, a plant, a frame and a vase on
  it, and a plant trails over the lowest board's edge.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, over every SKU of the built templates:

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Bar Stool | 905 | 2.2%, 13.2% | 51.1%, 55.0% |
| Office Chair | 641 | 13.7%, 14.6% | 53.7%, 56.7% |
| TV Unit | 464 | 32.8%, 32.8% | 57.6%, 57.6% |
| Shoe Storage | 261 | 4.6%, 16.7% | 51.3%, 71.7% |
| Wall Shelf | 275 | 6.0%, 11.9% | 56.1%, 58.4% |
| Storage Cabinet | 233 | 47.5%, 47.5% | 65.0%, 65.0% |

The lowest now is a backless stool on a sled frame at counter height, at 51.1%.
`tests/test_home_furniture_fill_1372.py` holds every SKU of the six types to 50%, with a
highlight and a shadow, and not flat. It also checks that each form of a standing piece stands on
a ground shadow the measure skips, and that a wall shelf has none.

![The first SKU of each of the six types, before (top) and after (bottom)](../images/home-furniture-fill-1372.png)

## Bathroom, decor, bench and vanity light

The second round redraws ten more types: the faucet, storage canister, bathroom storage and vanity
unit of `kit_bath_kitchen`, the artificial flowers, water feature, decorative accessory and garden
statue of `kit_decor_pieces`, and the bench and vanity light of `kit_home_variants`. They are drawn
close up in the same way, lit from the left and shaded to the right.

- **What stands on a floor has a ground shadow**: a canister, a vanity on legs, a bathroom tower or
  over-the-toilet unit, a potted floral, a fountain, a statue and a bench. A wall vanity, a wall
  unit, a vanity light and a wreath hang, so they have none. A faucet is drawn on its worktop or
  its wall-hung basin, and a decorative object on its shelf, so they have none either.
- **The drawn count is still the stated count** of sinks, doors, drawers, handles, shelves,
  canisters, pieces, basins and shades. Fewer canisters, basins on a vanity or shades are each
  drawn wider.

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Faucet | 240 | 18.8%, 18.8% | 52.8%, 52.8% |
| Storage Canister | 194 | 30.8%, 30.8% | 71.1%, 71.1% |
| Bathroom Storage | 233 | 33.6%, 33.6% | 63.9%, 63.9% |
| Vanity Unit | 670 | 44.6%, 44.6% | 67.8%, 67.8% |
| Artificial Flowers | 217 | 15.9%, 15.9% | 66.2%, 66.2% |
| Water Feature | 212 | 15.9%, 15.9% | 58.0%, 58.0% |
| Decorative Accessory | 344 | 29.5%, 29.5% | 54.5%, 54.5% |
| Garden Statue | 263 | 36.6%, 36.6% | 52.8%, 52.8% |
| Bench | 185 | 18.0%, 18.0% | 53.3%, 53.3% |
| Vanity Light | 227 | 22.2%, 22.2% | 71.7%, 71.7% |

The built templates draw each of the ten in one form, so the smallest and the median are equal.
`tests/test_bath_decor_fill_1372.py` holds every SKU to 50%, and every other combination of each
shape's params too (the lowest is a faucet, at 50.7%). It also checks which forms have a ground
shadow, and where the parts of each form are drawn.

![The first SKU of each of the ten types, before (top) and after (bottom)](../images/bath-decor-fill-1372.png)

The issue's other kits (plants, appliances, drinks, bags and small goods) are still to be redrawn.
