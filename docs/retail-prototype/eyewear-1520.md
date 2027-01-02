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
| `Sports & outdoors > Team & racket sports > Racket sports eyewear` | `Eyewear > Sports eyewear > Racket sports eyewear` | retail |
| the same, a pair rated for work as well | also `Eyewear > Protective glasses` and `Workshop & safety > Safety > Eye protection > Protective glasses` | retail |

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

**Racket sports glasses (slice 2).** The type `Racket Sports Glasses`
(`type_specs/racket_sports_eyewear.py`) sells squash, racquetball and pickleball glasses at
`Sports & outdoors > Team & racket sports > Racket sports eyewear`: six templates, derived to about
60 pairs at the ceiling build. Every pair states its `safety_rating`: `ASTM F803` (the racket
sports standard) or `ASTM F803 and ANSI Z87.1` (rated for the workshop too). Every pair is filed
under `Eyewear > Sports eyewear` as well; a pair with both ratings is a pair of protective glasses,
so it is also filed at both protective places, the Eyewear one and the Workshop & safety one,
beside the industrial lines. A pair rated for its sport alone stays out of them, so the three
protective places overlap a lot but not fully. The rating is drawn for each derived
pair, as its other values are: three of the six templates and about half the pairs carry both. A
derived pair's description is its template's with each changed value swapped for the new one, so
the templates state the coating, the frame style, the sport and the rating in the values' own words
and claim nothing that holds for one value alone ("darkens in the sun"). The drawing
(`racket_glasses`) is a one-piece lens in a padded frame, with temples (`Wraparound`) or an elastic
strap (`Strap`).
Its `size` (S to L) is a size axis (`size_axes.AXES`), as the ski goggles' is, so an S pair draws
smaller than an L.

**Still to come in gen#1520.** Men's and kids' sunglasses; prescription and reading glasses, with
pictures. Once the reading and prescription glasses sit there, Eyewear holds primary paths and
leaves `FILED_ONLY`.

`tests/test_eyewear_paths_1520.py` pins it: every pair at each primary path carries its Eyewear
path, the primary first; no other retail product gains a path; in the golden catalog only the
protective glasses are filed twice. `tests/test_racket_sports_eyewear_1520.py` pins the racket
sports glasses: about 60 pairs, every one under Sports eyewear, the work-rated ones and only they
at both protective places, and every description in agreement with its pair's attributes.
`tests/test_racket_sports_eyewear_rules_1520.py` checks the same path
rule, the drawing's marks, the rows and the decoys without a build, so the `mutants` job can run on
them.
