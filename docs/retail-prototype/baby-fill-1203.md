# Baby clothes and nursery pieces that fill their picture (gen#1203)

Before gen#1203 the baby clothes and baby gear of row 20 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small and flat on the sheet: every SKU of
`kit_baby`'s eight types painted one solid fill with no highlight, and most of them painted under
a third of the product area. Slice 1 redraws those eight types; the seven `kit_baby_gear` types
(baby bottle, stroller, high chair, baby monitor, crib, car seat and baby wipes) are a later
slice.

**Each part is fitted to the frame, lit and shaded.** A garment or a nursery piece is measured as
drawn, hood, mitts and sleeves included, and scaled to `kit_baby.FRAME`, the product area less a
margin for the outline (`_fitted`). It may stretch up to 1.3 times more one way than the other
(`STRETCH`), so a baby grow laid flat still reads as one. A part drawn with its mirror is lit on
its left half and shaded on its right (`_lit`), translucent over the record's fill, so a print
keeps its pattern. Each piece stands on a ground shadow as wide as it is, but for the hanging
organizer, which hangs.

- **Sleepsuit, bodysuit, puddlesuit, snowsuit and all-in-one**: the body is drawn wider, the
  hood sits lower on the shoulders, and the sleeves and feet are lit with the body. The smallest
  age size's rung is 0.86 (`size_ladder_families/baby.py`), so it draws at 0.86 / 0.90 = 0.96 of the
  largest and still fills half the product area.
- **Baby blanket**: a pram blanket is drawn 256 x 292 and a cot blanket 312 x 320 (they were
  172 x 224 and 248 x 296, `BLANKET_SIZES`); a flat blanket is lit on its left and shaded on its
  right, and a swaddle's wrap is lit and its fold shaded.
- **Nappy caddy and nursery storage**: the tote, the fabric basket, the cube bin and the hanging
  organizer each get a lit and a shaded side; the caddy, the basket and the organizer are fitted
  to the frame.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates (minimum, median, maximum). No
SKU is flat after the redraw; every one was before.

| type | SKUs | before | now |
|---|---|---|---|
| Baby Bodysuit | 455 | 13.3% / 26.7% / 50.5% | 53.6% / 60.1% / 67.6% |
| Sleepsuit | 427 | 10.5% / 26.3% / 59.3% | 51.7% / 57.5% / 66.5% |
| Puddlesuit | 112 | 12.3% / 23.7% / 39.8% | 50.6% / 56.2% / 63.3% |
| All-in-One | 224 | 14.7% / 28.6% / 48.2% | 51.3% / 55.4% / 60.4% |
| Snowsuit | 140 | 15.4% / 31.2% / 50.9% | 51.6% / 56.2% / 61.7% |
| Baby Blanket | 17 | 33.7% / 33.7% / 64.2% | 65.4% / 65.4% / 87.4% |
| Nappy Caddy | 17 | 36.6% / 36.6% / 36.6% | 60.7% / 60.7% / 60.7% |
| Nursery Storage | 17 | 41.5% / 42.8% / 57.3% | 56.7% / 65.9% / 65.9% |

None of the eight types is a named exception: each one leaves
`tests/data/picture_fill_exceptions_1373.json`.

`tests/test_baby_fill_1203.py` renders every SKU of the eight types, and every combination of
each shape's params, and holds each one to 50% of the product area with a highlight and a shadow,
and no single solid color painting most of it. It also pins `_fitted`: a drawing fills the frame
and stands on a shadow as wide as it is, a hanging one has no shadow, and a drawing with nothing
to measure is left as it is.

A title can name the hem of the five garments ("Baby Bodysuit with Yellow Hem"). `details.overlay`
reads the scale and both translates of the group `_fitted` draws them in, so the named hem is
painted on the bottom of the torso as it is drawn, on both legs; the same test file checks it for
every combination of each garment's params.

![Sleepsuits, puddlesuits, bodysuits and all-in-ones (rows 1 and 2), then snowsuits, blankets, nappy caddies and nursery storage (rows 3 and 4), each before (above) and after (below)](../images/baby-fill-1203.png)
