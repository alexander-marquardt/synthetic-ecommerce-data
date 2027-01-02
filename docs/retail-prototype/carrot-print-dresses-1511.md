# Carrot-print dresses for women and girls, never orange (gen#1511)

`carrot` has three readings in the catalog: the vegetable, the brand Carrot Computer and clothing
whose title says carrot (the carrot-fit jeans). `carrot dress` found no dress with a carrot on it,
so a search test could not separate a print from the other two. Two print-range styles
(`prints.py`) now carry an all-over carrot print:

| Product | Path | Grounds (`color`) | Sizes |
| --- | --- | --- | --- |
| `PLT-DRS-CARROT`, *Carrots Print Tea Dress*, Larkmoor | Womens > Dresses > Tea Dresses | Cream, Navy | XS to XL |
| `PLT-DRSK-CARROT`, *Girls Carrots Print Dress*, Little Fernby | Kids > Girls > Dresses | White, Navy | 3-4 to 9-10 Yrs |

Each states `pattern: print` and the print's own attributes, `motif: Carrot`, `motif_count` and
`print_placement: all-over`; no attribute is new. The picture is the dress drawn in the carrot
motif (the kit's `carrot` drawing) as a half-drop repeat on the ground color.

**Never orange.** The ground is the SKU `color`, and no ground is an orange value, so a
`Color: Orange` filter and the orange dresses of gen#1510 never take these. The carrots are inked
orange in the picture only; no title or description says orange.

**The title.** It follows the range's naming rule (a repeat says the plural, *Carrots Print*), and
a kids line under `Kids > Girls` heads its print titles *Girls*, as the girls' dresses read, where
other kids lines say *Kids'* (`prints._title_head`).

**The range rules hold.** A dress range may print vegetables now, for women and for girls
(`motifs.ALLOW`). No category path is more than a quarter prints (`prints.MAX_PRINT_SHARE`), so the
tea dress line gained three plain styles beside its two prints, and the new girls' line holds three
plain dresses beside its one.

The Dress type carries one more apparel decoy, a fourth of class 3
(`decoy_apparel._AUDIENCE_DECOYS`): `PLT-DA08303`, *Red Mini-Me Dress*, under Midi Dresses. Its 40
decoys stay at a tenth of its 392 styles (`tests/test_retail_apparel_decoys_311.py`), and the other
39 are as they were.

**No other style moves.** The eight styles of the range (`prints.CARROT_RANGE`) are left out of the
passes that weigh one style against another: the missing main colors, the other styles' sale
prices and the sources the decoys clone (`scale.templates`, `decoy_apparel.build`). In those passes
they took colors from the Girls' Party Dress, the Plain Tea Dress and the Midi Tea Dress. They take
a sale pass of their own, which puts one tea dress and one girls' dress on sale.

In the scaled catalog, a derived tea dress may take either motif of its leaf (lemon or carrot,
`scale._redraw_motif`), and keeps its template's grounds, so a derived carrot dress is never orange
either.

`tests/test_carrot_print_dresses_1511.py` holds the two dresses, their print, their size runs and
that no ground, title, description or brand says orange or carrot where it must not.
It also holds the three dresses' colors, and that the range has its own part of the sale.
