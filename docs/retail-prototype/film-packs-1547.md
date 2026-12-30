# Pads and panty liners as glossy film packs (gen#1547)

Sanitary pads, incontinence pads and panty liners were flat line drawings: one solid color over
most of the pack and no shadow. They are drawn as the real packs now, lit from the upper left.
`domains/retail/film_pack.py` holds what they share: the film, its folds, the pad and its quilting.

- **Pads** (`sanitary_pad_pack`, `pad_pack`) are a filled film pack: a crimped seal, creases
  gathered from it and tucked at the corners, a streak of gloss and a shadow on the ground. The pad
  on the front is soft quilted cotton with a grooved core, and casts its own shadow on the film.
- **Panty liners** (`liner_pack`) are sold in a box, so the box stays: it is overwrapped in film,
  folded into an envelope on its end, with a quilted liner in front.
- **What the title states is still drawn.** Wings out or not, a thick maxi edge or a thin one, one
  drop per absorbency step, a moon for overnight, the liner's length, a sprig or an aloe plant. The
  drops stand on a pale strip, so they read on a blue pack too. An incontinence pad has gathered
  sides, which a sanitary pad has not.

| type (shape) | area before, % | area now, % |
|---|---|---|
| Sanitary Pads (`sanitary_pad_pack`) | 64 | 67 |
| Incontinence Pads (`pad_pack`) | 64 | 67 |
| Panty Liners (`liner_pack`) | 56 | 62 |

`tests/test_personal_care_fill_1207.py` holds every style of the three, at every pack count sold,
to at least half of the product area, a highlight, a shadow and not being flat
(`picture_fill_1129.measure`).

Eight products before (main at `dd7f91ee`, top row) and after (bottom row):

![Sanitary pads, panty liners and incontinence pads, before and after](../images/film-packs-1547.png)
