# Work gloves and insulated work gloves (gen#1521, slice 2)

`Hand protection` held the cut-resistant gloves only, so a search for "work gloves" met no plain
pair in the industrial catalog. Two modelled types join them:

| Type | Path under `Workshop & safety > Safety > Hand protection` | Also filed at |
| --- | --- | --- |
| `work_gloves` | `Work gloves` | nowhere else |
| `insulated_work_gloves` | `Insulated work gloves` | `Mens > Accessories > Gloves` |

A product is one brand's glove of one `Style`, `Material`, `Coating` and `Color` (an insulated one
has a `Lining` as well), and its SKUs are a run of neighbouring EN ISO 21420 hand sizes, as the
[cut-resistant gloves](cut-resistant-gloves-834.md) are. The styles are the usual kinds: a coated
knit, a dotted knit (not insulated), a leather driver, a leather palm and a mechanic's glove. They
are generated, not read from one maker's guide, so a line claims no standard and no cut or cold
rating. The price is a declared estimate, not a census figure.

**Two places.** `domains/industrial/multi_path.py` files a glove in each section it suits, its own
place first, in `category_paths`:

* An insulated work glove is a winter glove, so it is in the Mens gloves too. Its title reads
  "Insulated Winter Work Glove". All of its SKUs land in that section, so the type's share is small.
* A cut-resistant glove with a `Latex` palm, the dip of a gardening glove, is also at
  `Garden > Garden tools > Gardening gloves`. The other cut-resistant gloves keep one path.

The leather gardening gloves of the retail catalog are filed at `Work gloves` as well
([gloves-sections-1521](../retail-prototype/gloves-sections-1521.md)).

**Picture.** The pair of the cut-resistant gloves, painted in the glove's `Color` and dressed by its
style: the dip or dots and a ribbed cuff, finger seams, a leather palm and wide cuff, or a knuckle
pad and wrist strap. An insulated pair has the pale pile of its lining turned out over each cuff.

`tests/test_type_work_gloves.py` and `tests/test_type_insulated_work_gloves.py` run the per-type
gates, and `tests/test_industrial_glove_paths_1521.py` holds the paths.
