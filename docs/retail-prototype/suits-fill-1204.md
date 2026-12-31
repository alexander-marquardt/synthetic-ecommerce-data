# Suits are drawn as their pieces, in their own cloth (gen#1204, suits)

Seven product types had flat drawings that filled as little as 8% of the product area. Each has a
shape of its own, so the shapes are redrawn whole, by `kit_suits`, `kit_suit_sets` and
`kit_formal_accessories`.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Suit Jacket | a jacket on its satin lining: notch, peak or shawl lapels, two or three buttons, flap pockets, a chest welt and cuff buttons | 16% to 48% | 67% to 71% |
| Suit Trousers | pressed trousers folded over at the knee, their hems beside the seat | 11% to 35% | 53% to 55% |
| Waistcoat | two pointed fronts over a satin back, two welt pockets, four to six buttons | 8% to 29% | 56% to 64% |
| Dinner Suit | a jacket with satin lapels and jetted pockets, over trousers with a satin braid | 19% to 59% | 64% to 73% |
| Trouser Suit | a woman's jacket (single or double breasted, or collarless) over slim, straight or wide trousers | 9% to 28% | 58% to 69% |
| Boys Suit | a jacket and trousers, and the waistcoat of a three piece suit | 9% to 36% | 63% to 73% |
| Formal Accessories | five products, below | 10% to 28% | 54% to 80% |

Every one of the 5,497 SKUs was flat before and none is now. The fill is measured on the plain sheet
with `picture_fill_1129.measure`, over every SKU of the built templates. None sells a pack of more
than one. The smallest size is drawn at 88/90 of the largest (`size_ladder.BOTTOMS`). No type needs
a floor of its own.

![Suits and accessories, before (top) and after (bottom)](../images/suits-1204.png)

## True proportions

A piece is cut in centimeters (`kit_suit_parts.Lay`): a 74 cm jacket, 107 cm trousers with a 41 cm
waist, a 65 cm waistcoat. Nothing is widened to reach the floor.

- Trousers laid open at full length are under half as wide as they are long and fill about 40%. So
  the ones sold alone are folded over at the knee (`kit_suits.FOLD`), as on a shop's shelf. The
  lower legs are the same outline, reflected in the fold.
- A suit lies at one scale: the jacket at the left, over its trousers at full length. A boy's
  waistcoat lies below the jacket. Each piece the record counts can be seen and counted.

## Formal accessories

| Item | Drawn as | Fill now |
| --- | --- | --- |
| Tie | rolled up, its front blade laid out to the point; a knitted tie ends square, and a striped one is striped on the slant | 62% to 68% |
| Bow Tie | tied, on its neck band with the slide that sets its length | 54% |
| Braces | a Y back with a leather patch, two slides and three clips, the straps laid in bends | 80% |
| Cummerbund | five pleats across the front, the strap and its buckle looped behind | 74% |
| Pocket Square | folded for a breast pocket, four points up, each with its rolled hem | 71% |

## The cloth

`suit_looks` reads the cloth from the record's `material`, `fabric` or `finish` and puts it in the
drawing's params as the image is drawn. `kit_suit_parts.CLOTHS` weaves it: herringbone, birdseye,
tweed, twill, tonic, flannel, linen, crepe, barathea, mohair, velvet, satin, silk, knit, cotton, a
textured basket weave, or plain worsted for a record that names none of these. A checked blazer
keeps its check. No record states a pinstripe, so none is drawn.

Outlines are in the kit's ink, which a house style redraws in its brand's color. A dark cloth gets a
fine light line along them too, so its seams show. A hem, waistband or cuffs named in another color
are colored on the garment's own outline.

`tests/test_suits_fill_1204.py` holds every SKU to 50%, a highlight and a shadow, and checks the
cloths, pieces, named parts, colors, the sheet's edge and the brand's logo.
`tests/test_suit_drawings_1204.py` checks the drawings without a build.
