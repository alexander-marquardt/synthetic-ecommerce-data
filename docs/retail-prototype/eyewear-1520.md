# The Eyewear section (gen#1520)

Glasses sat in four unrelated corners: sunglasses under `Womens > Accessories`, ski goggles and
swimming goggles under their sports, protective glasses under `Workshop & safety`. A shopper who
browsed for glasses found no section for them. `Eyewear` is now a retail department
(`core/departments.RETAIL`), and every pair already in the catalogue is filed there too, as a
further path in `category_paths` (the mugs' mechanism, gen#602,
[retail-prototype.md](../retail-prototype.md), "A product at several category paths"). Each pair
keeps the place it had, and that place stays its primary `category_path`.

| Primary path | Also filed at | Domain |
| --- | --- | --- |
| `Womens > Accessories > Sunglasses` | `Eyewear > Sunglasses > Womens sunglasses` | retail |
| `Sports & outdoors > Winter sports > Ski goggles` | `Eyewear > Sports eyewear > Ski goggles` | retail |
| `Sports & outdoors > Swimming > Swimming goggles` | `Eyewear > Sports eyewear > Swimming goggles` | retail |
| `Workshop & safety > Safety > Eye protection > Protective glasses` | `Eyewear > Protective glasses` | industrial |

The sunglasses sit under `Womens sunglasses`, not on `Sunglasses` itself, because men's and kids'
sunglasses join that node later and a leaf is never a parent.

**Industrial lines filed twice.** The protective glasses are the first industrial lines with a
second path. A line keeps its primary path in `ProductLine.category` and the further ones in
`ProductLine.also_filed`; `domains/industrial/multi_path.py` names them by the rooted primary path,
and `core/emit.py` writes them as `category_paths` on the nested and the flat documents, in the
retail shape. The flat `text` holds the primary path and then the nodes the further paths add, so
`eyewear` reaches a pair of protective glasses. The prism projection (`prism/index.py`) makes
`category_path_joined` the union of both trees.

**Eyewear holds no primary path yet.** Every pair there is counted in its own department, so the
retail figures and the catalogue mix ([catalogue-mix-837.md](../catalogue-mix-837.md)) show
Eyewear at 0 SKUs, and `tests/test_retail_departments_281.py` lists it in `FILED_ONLY`.

**Still to come in gen#1520.** Racket sports eyewear (squash, racquetball) under
`Sports & outdoors > Team & racket sports`, with the pairs rated for both sport and work in all
three protective places; men's and kids' sunglasses; prescription and reading glasses, with
pictures. Once the reading and prescription glasses sit there, Eyewear holds primary paths and
leaves `FILED_ONLY`.

`tests/test_eyewear_paths_1520.py` pins it: every pair at each primary path carries its Eyewear
path, the primary first; no other retail product gains a path; in the golden catalog only the
protective glasses are filed twice.
