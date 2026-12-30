# Safety boots in the boots section and the safety section (gen#1519)

A retailer lists a safety boot in its boots section, and a trade supplier lists it in its safety
section. The catalog filed each safety boot at one path, `Mens > Shoes > Boots > Safety boots`, so a
shopper who browsed the industrial `Workshop & safety > Safety` tree never met one. The demo also
had no product that sits in both a retail section and an industrial one.

**Two paths, one document.** Every safety boot keeps its primary path and is also filed at
`Workshop & safety > Safety > Foot protection > Safety boots`, through `category_paths`, as the mugs
are (gen#602, `multi_path.py`). `Foot protection` sits beside the industrial `Eye protection`,
`Hand protection` and `Hearing protection`. The decoy safety boots of `decoy_apparel.py` ("Brown
Wellington Safety Boots", "Safety Boots with Black Sole") are safety boots, so they are filed at both
paths as well. The industrial path is always a second path: no product has it as its primary path.
The only other retail products under `Workshop & safety` are the leather gardening gloves, also filed
at `Hand protection > Work gloves` ([gloves-sections-1521.md](gloves-sections-1521.md)).

**The women's range.** `footwear_rows.py` adds one women's style, `FTW-WSAFS3`, the "Composite Toe
Safety Boots S3" by Ferrowick Denim. It is cut on the women's chart in UK 3 to 9, Standard and
Wide, in Black leather, Honey nubuck and Grey nubuck, with a composite toe cap and midsole, rated S3
to EN ISO 20345. Like the men's boot, it is sold in the Footwear and Workwear & PPE departments, and
it is drawn as the `safety_boot` kind with its S3 tag, in the same textured style as every other
shoe (`kit_footwear.py`). The scaled build sells it in every UK size and color (gen#935).

The men's range does not move. `decoy_apparel.NOT_EXEMPLARS` keeps the women's style out of the
decoy pool and out of derivation (`scale.left_out`). As a second exemplar it took half of the men's
decoys to `Womens`. As a template it took the men's range names, and it put its composite toe into the
`toe` pool that the two roots share (a value pool is keyed by leaf, and both leaves are `Safety
Boots`). A derived men's boot then read "Composite Toe Cap" over a steel `toe_cap` and midsole.
`scale_text.TYPE_FROZEN_KEYS` freezes `toe` for safety boots, so a re-draw cannot split those facts.

**On the ceiling build** (`retail_figures.ceiling()`, seed 0):

| Range | Styles | SKUs |
| --- | --: | --: |
| Mens safety boots, before | 18 | 584 |
| Mens safety boots, after | 18 | 584 |
| Womens safety boots, after | 1 | 96 |
| Under `Foot protection`, after | 19 | 680 |

**Category word lists.** The catalogue repository builds its category word lists from the nodes in
`category_path_joined` at load time, and it selects each list by path. `CATEGORY` takes every node.
`CATEGORY_INDUSTRIAL` (`under: [Hardware, Tools, "Workshop & safety"]`) takes `Workshop &
safety/Safety/Foot protection` and the `Safety boots` leaf under it. `CATEGORY_RETAIL` takes
`Womens/Shoes/Boots/Safety boots`, the new women's node. `CATEGORY_KIDS_FOOTWEAR` (`below: Shoes`)
does not take the industrial node, because it is not under `Shoes`.

`tests/test_retail_safety_boot_paths_1519.py` checks all of this on the ceiling build.
