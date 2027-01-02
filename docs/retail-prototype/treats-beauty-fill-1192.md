# Bouquets, puddings, panettones, earrings, powders and gel socks (gen#1192)

Seven more of the types `kit_more` draws were flat line drawings. Each is now drawn as the real
product: textured, with a highlight and a shadow. `kit_more` still names the shapes; the drawings are
in `kit_bouquets`, `kit_festive_bakes`, `kit_earrings` and `kit_powders`.

**What a picture shows is read from its record.** `treats_beauty_looks.ROWS` maps the words of a title
or a description to a drawing param, and `treats_beauty_looks.params` adds it as the image is drawn.

- **Bouquet**: open roses, petal by petal. Each comes as its record says: twelve red roses in kraft
  paper with a gold ribbon, orange roses with gerberas and eucalyptus in a paper collar, blush roses
  with gold eucalyptus, white roses with gold ruscus in a gift box, and pink roses standing in a bag of
  water. A record that states no number shows nine flowers.
- **Christmas Pudding**: a dark, moist dome with cherries, raisins and orange zest, brandy sauce
  running down it, and glossy holly, on a gilt-edged plate.
- **Panettone**: a scored, domed crust over a printed paper case, with a slice before it that shows the
  crumb, its cranberries and its candied orange peel.
- **Earrings**: a pair, close up, with no card, since no record names one. A stud is a cut stone held
  by four claws in the record's metal, or a domed disc of mottled resin, with its post and butterfly
  back in sight. A hoop has a faceted drop of the stated stone.
- **Highlighter**: an open compact. The pressed powder is in the record's shade, glints, and shows in
  the mirror of the lid.
- **Face Powder**: a clear jar of loose powder with its sifter, its lid and a puff.
- **Foot Cream**: the one Foot Cream drawn with the `socks` shape is a pair of moisturizing gel socks,
  so it is drawn as that. One sock is turned inside out to show its gel lining.

| Type | SKUs | Fill before | Fill now |
| --- | --- | --- | --- |
| Bouquet | 5 | 42.9% | 61.6% to 83.9% |
| Christmas Pudding | 1 | 34.6% | 63.9% |
| Panettone | 1 | 37.4% | 77.1% |
| Earrings | 4 | 44.1% | 52.3% to 59.9% |
| Highlighter | 1 | 36.0% | 76.6% |
| Face Powder | 1 | 29.6% | 71.8% |
| Foot Cream | 1 | 34.9% | 55.9% |

The fill is measured on the plain sheet, over every SKU of the built templates; none is sold in a
pack or in sizes. The `kit_more` Cardigan is still to do: it gets the look of the `kit_garments` one
(gen#1189).

`tests/test_treats_beauty_fill_1192.py` holds every SKU to half of the area, a highlight and a shadow.
Each form's digest is pinned in `tests/data/treats_beauty_drawings_1192.json`: a changed drawing fails
there until it is looked at and pinned again.

![The fourteen products of the seven types, before (top) and after (bottom)](../images/treats-beauty-fill-1192.png)
