# Basic clothing: underwear, snow trousers, rompers, leotards, overalls (gen#1450, slice 3, rank 10)

In a sample of 2,400 US shopper queries, basic clothing the catalog did not carry was the tenth
most asked-for group of products (18 of the queries). This cut adds seven types, each with a spec
of its own, a leaf of its own and a drawing of its own in `kit_basic_clothing.py`.

| Type | Spec | Leaf | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Kids Underwear | `type_specs/kids_underwear.py` | `Kids > Underwear` | `kit_basic_clothing.kids_underwear` | `style` (3) |
| Snow Trousers | `type_specs/snow_trousers.py` | `Sports & Outdoors > Winter Sports > Snow Trousers` | `snow_trousers` | `style` (3) |
| Romper | `type_specs/romper.py` | `Womens > Rompers` | `romper` | `sleeve` (3) |
| Leotard | `type_specs/leotard.py` | `Kids > Girls > Leotards` | `leotard` | `sleeve` (3) |
| Overalls | `type_specs/overalls.py` | `Kids > Overalls` | `overalls` | `length` (3) |
| Baby Trousers | `type_specs/baby_trousers.py` | `Kids > Baby > Baby Trousers` | `baby_trousers` | `style` (3) |
| Girls Skirt | `type_specs/girls_skirt.py` | `Kids > Girls > Girls Skirts` | `girls_skirt` | `style` (3) |

Underwear for adults was already in the catalog (`Mens > Underwear`, `Womens > Lingerie >
Pants`); what it lacked was underwear for children. Dungarees and salopettes are the British
names of overalls and of bib snow trousers: the overalls' and the bib snow trousers' text names
them. The school skirts stay in `Kids > School Uniform` and the baby snowsuits in `Kids > Baby`.

The types are not derivable: a drawn value is the whole drawing, so there is one row for each and
no two rows share a picture. The row helper is in `basic_clothing_rows.py`, with the babywear
range's colors, sizes and brands. A SKU is a color in a size: an age for children, a letter for
adults.

## Colors, attributes and decoys

Each type offers the six main colors (gen#275) across its rows, and some rows also pink, grey or
navy. Each row states the drawn attribute and its `material`, which no picture shows. A clothing
type's `fabric` facet is derived from that material (`facet_leaves.MATERIAL_FABRICS`), as a dress's
is. No kids' underwear title says "pants": that search finds the adult underwear leaves (gen#780).

The six clothing types carry the apparel decoys of their `ApparelPlan` (gen#311), each with three
real compounds (`tests/decoy_real_compounds/basic_clothing.py`). No compound names a drawn value of its
own type: a "Tutu Skirt" cloned from the tiered skirt would deny its own picture. A class 1 decoy names a part in a
color ("Baby Trousers with Red Waistband") and its picture colors that part, so each of the six
shapes registers the part it draws, beside the shapes in `kit_basic_clothing.py`: the waistband
of kids' underwear, baby trousers and girls' skirts, the romper's tie belt, the leotard's neck
trim and the overalls' bib pocket. Snow trousers are winter sports
gear, so they carry two authored decoys instead, as Sports & Outdoors types do: a class 4 that
names a jacket, and a class 6 whose range name holds a color word they are not sold in. Like every
Sports & Outdoors type (gen#368), they also get two class 8 decoys from other departments, a cushion
and a tote bag printed with snow trousers (`feature_decoys/basic_clothing_1450.py`). Their row is
in `docs/retail-sports-tree.md`.

## Pictures

Each garment is laid flat and seen from the front, drawn as its left half and mirrored. Every
style fills half its picture or more in every color it is sold in (gen#1373). The buttons, buckles
and clips keep their own colors; the garment takes the record's color.

`tests/test_retail_basic_clothing_1450.py` holds the group to these rules.
