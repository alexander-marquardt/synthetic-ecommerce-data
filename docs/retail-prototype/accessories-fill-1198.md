# Handbags, totes, purses, umbrellas, necklaces, bracelets and rings fill half the product area, lit and shaded (gen#1198, slice 3)

Slice 3 of gen#1198 redraws the seven shapes of `kit_accessories.py` close up, so each picture
fills at least half of the product area (`house_styles.TURN_AREA`) and is lit from the upper left:
lighter at the left, shaded at the right and along the bottom. None of them stands on a ground
shadow.

- **Handbag, tote bag and purse**: each body is drawn as large as the frame holds, lit as a bag is,
  with its flap, clasp, pocket or card slots on its face.
- **Umbrella**: `open` is a dome with a scalloped hem, seen a little from below so its underside
  shows. `closed` is furled and strapped, laid diagonally.
- **Necklace**: a `choker` is a band seen from above and in front. A `pendant`, a `chain` and a
  `layered` necklace are loops of oval links laid flat. In a chain, a link seen flat shows its
  hole, and the link after it is seen edge on, under a dark wash. The wash is translucent so that
  a silver or steel chain, which has no hue, still reads as shaded.
- **Bracelet**: a `bangle` is a closed band seen from above and in front, its inside showing. A
  `cuff` is the same view of an open band: the opening is cut out of the far rim and wall, so the
  sheet shows through it whatever its color. A `chain`, a `beaded` loop and a `charm` chain are laid flat.
- **Ring**: the band is seen from above and in front, its inside showing, with its signet face,
  stone or second and third bands.

A handbag's, an umbrella's, a necklace's, a bracelet's and a ring's smallest size is drawn at
0.86 / 0.90 = 0.96 of the line's largest (`size_ladder_families/accessories.py`).

Some forms keep a named floor under half in `tests/test_accessories_fill_1198.py`. Each is a thin
product drawn as large as the frame holds:

| Form | Why it cannot fill half | Floor |
| --- | --- | --- |
| Furled umbrella (`closed`) | a slim rod laid diagonally | 0.18 |
| Pendant necklace | an open loop of links with one pendant | 0.14 |
| Chain necklace | an open loop of links | 0.12 |
| Layered necklace | two or three open loops of links | 0.15 |
| Chain bracelet | an open loop of links | 0.10 |
| Beaded bracelet | an open loop of beads | 0.30 |
| Charm bracelet | an open loop of links with its charms | 0.13 |

Necklace (most common pack: a pendant, 15%) and Umbrella (most common pack: a furled compact,
19%) are listed under `named_floor` in `tests/data/picture_fill_exceptions_1373.json`.

| Type | Shape | Fill before | Fill now |
| --- | --- | --- | --- |
| Handbag | `handbag` | 8% to 38% | 54% to 63% |
| Tote Bag | `tote_bag` | 36% to 40% | 61% to 67% |
| Purse | `purse` | 27% to 53% | 61% to 81% |
| Umbrella | `umbrella` | 5% to 31% | 19% (furled, named floor) to 62% |
| Necklace | `necklace` | 0% to 4% | 13% (chain, named floor) to 63% |
| Bracelet | `bracelet` | 0% to 14% | 11% (chain, named floor) to 64% |
| Ring | `ring` | 3% to 16% | 55% to 83% |

Before, every SKU of these types was flat. None is now. Both columns are measured on the
plain sheet over every SKU of the built templates, with `picture_fill_1129.measure`.

![Each form, before (top of each pair) and after (bottom)](../images/accessories-fill-1198.png)

`tests/test_accessories_fill_1198.py` holds every SKU and every form of these shapes to 50% (or its
named floor), with a highlight and a shadow, and every form inside the product area. It also holds
a cuff open through its far rim and wall, and a bangle closed.
