# Belts, co-ord sets, outfit sets, hangers and filled gift bags, drawn textured (gen#1194)

**In short:** coiled belts, co-ord sets, outfit sets, packs of hangers and filled gift bags fill their picture.

Five categories of gen#1194's list that `kit_round4` drew small. Each has a textured look
([textured-looks-1559](textured-looks-1559.md)) in `kit_textured_outfits`, with a highlight, a
shadow and its own materials, over at least half of the product area.

- **Belt** (`belt`): rolled up, as it is sold, with its buckle, keeper and punched tip at the front.
  The jeans belt is wide with a brass roller buckle, the slim one has a steel pin buckle, and the
  brogue one is punched along both edges. A Belt in shape `belt_buckled` is gen#1198's.
- **Co-ord Set** (`outfit_set`): a long-sleeved top over wide, pressed trousers, both in the SKU's
  color, with a boat, slash, tied or round neck. The flat drawing gave the top the color of the
  row's first colorway, so a red set showed a black top.
- **Outfit Set** (`outfit_set`): a cotton tee in its own color over five-pocket jeans.
- **Hanger** (`hanger`): every hanger of the pack, in the SKU's color. Shoulders for a shirt, notched
  velvet for a dress, clips for jeans and trousers, clips holding denim shorts, grips with tea
  towels, and twelve loops for scarves. The flat drawing hung jeans from all of them.
- **Gift Set** (`gift_bag`): the bag filled with the three products its record lists, in tissue. The
  Gift Bag, which is sold empty, keeps its own drawing.

`textured_looks.KINDS` names the kind by a word of the title. A pack of hangers draws its own count
(`pack_copies.SELF_DRAWN_SHAPES`), so it is not laid out as copies. The smallest co-ord size is
drawn at 86/90 of the largest. A contrast waistband is the look's own band.

| Category | Fill before | Fill now |
| --- | --- | --- |
| Belt | 8% | 70% to 78% |
| Co-ord Set | 14% to 36% | 69% to 76% |
| Outfit Set | 35% to 36% | 72% |
| Hanger | 27% to 47% | 56% to 73% |
| Gift Set (`gift_bag`) | 42% | 64% to 68% |

The fill is measured on the plain sheet, over every SKU of the built templates.
`tests/test_textured_looks_1559.py` holds each SKU to a highlight, a shadow and 50%, and the Gift
Bag's pictures to the bytes they had.

![Belt, Co-ord Set, Outfit Set, Hanger and Gift Set, before (top) and after (bottom)](../images/outfits-1194.png)
