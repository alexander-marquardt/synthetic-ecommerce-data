# Soft toys sewn, bath toys molded (gen#1197)

Soft Toy and Bath Toy drew the flat motifs of `kit_motifs`, so a knitted owl, a duckling and a set of
nesting cups were one bird. Each is now drawn as the product its record describes. This is the first
slice of gen#1197. The same motifs as a Night Light, a Toy Figure or a Christmas Decoration keep their
flat drawing until their own slices.

| Type | Motif | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| Soft Toy | bird | a round owl, a flat owl with long wings and a loop, a small bird with a crinkly tummy, a duckling, a seagull | 24% | 54% to 71% |
| Soft Toy | cat | a floppy cat, a lion mascot in a cap, a beast in a velvet cape, a ghost's cat with glowing eyes | 25% | 63% to 71% |
| Soft Toy | dinosaur | a big-footed one with soft spines, a long-necked one that sits on weighted feet | 19% | 57% to 60% |
| Soft Toy | star | a squashy star with a stitched face | 21% | 57% |
| Soft Toy | whale | a long whale with a ribbed belly and a stitched smile | 27% | 55% to 56% |
| Bath Toy | bird | a bath duck; four nesting cups, a bird molded on each | 24% | 58% to 62% |
| Bath Toy | cat | three cats cut from a thick sheet | 42% | 84% |
| Bath Toy | dinosaur | a squeezy dinosaur that squirts from its mouth | 19% | 60% |
| Bath Toy | whale | a squirter that opens at a seam; a whale over three cups that pour, sieve and sprinkle | 27% | 62% to 75% |

All 49 pictures were flat, and none is now. The fill is the least and the most over every SKU of
the built templates, on the plain sheet.

- **Which toy** is read from the product's type, its shape and the words of its title
  (`toy_looks.TOYS`). A derived style keeps the words of its template, so it keeps the toy.
- **The material** is the record's `fabric` or `material`. A soft toy is sewn in plush, faux fur, knit,
  corduroy or cotton (`kit_plush_parts.CLOTHS`); one that names no cloth is plush. A bath toy is glossy
  rubber or plastic, satin silicone, or matte foam with open pores (`kit_plush_parts.SKINS`). A bath
  toy that names two materials is drawn in the first.
- A bath toy's outline is thinner than 2.5, because some house styles dash a wider one, and a dashed
  line on rubber reads as a seam.
- A film's emblem still sits on the toy's tummy or breast.

The drawings are in `kit_soft_toys` and `kit_bath_toys`. The outlines and materials they share are in
`kit_plush_parts`.

`tests/test_soft_bath_toys_fill_1197.py` holds every SKU to a highlight, a shadow, 50%, the sheet's edge
and its brand's logo. `tests/test_plush_parts_1197.py` holds every toy to 50% in each material the
scaled build may derive it in.

![Fourteen toys, before (top) and after (bottom)](../images/soft-bath-toys-fill-1197.png)
