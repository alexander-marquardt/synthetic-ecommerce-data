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

**Eyewear holds primary paths too (slice 3).** The prescription and reading glasses sit at
`Eyewear > Glasses` as their one path, so `tests/test_retail_departments_281.py` no longer lists
Eyewear in `FILED_ONLY`. Every other pair keeps its own department as its primary path and is
counted there.

**Racket sports glasses (slice 2).** The type `Racket Sports Glasses`
(`type_specs/racket_sports_eyewear.py`) sells squash, racquetball and pickleball glasses at
`Sports & outdoors > Team & racket sports > Racket sports eyewear`: six templates, derived to about
60 pairs at the ceiling build. Every pair states its `safety_rating`: `ASTM F803` (the racket
sports standard) or `ASTM F803 and ANSI Z87.1` (rated for the workshop too). Every pair is filed
under `Eyewear > Sports eyewear` as well; a pair with both ratings is a pair of protective glasses,
so it is also filed at both protective places, the Eyewear one and the Workshop & safety one,
beside the industrial lines. A pair rated for its sport alone stays out of them, so the three
protective places overlap a lot but not fully. The rating is not in the title, so a derived pair
keeps its template's: three of the six templates carry both. The drawing (`racket_glasses`) is a
one-piece lens in a padded frame, with temples (`Wraparound`) or an elastic strap (`Strap`).

**Prescription and reading glasses (slice 3).** Two types sit under `Eyewear > Glasses`, a node
that names their head noun, so `Eyewear` does not hold three `... glasses` siblings (tree rule b,
`tree_guard.py`; `Protective glasses` is the third).

| Type | Path | Title | SKU axis |
| --- | --- | --- | --- |
| `Prescription Glasses` | `Eyewear > Glasses > Prescription glasses` | shape: `Round Prescription Glasses` | frame color |
| `Reading Glasses` | `Eyewear > Glasses > Reading glasses` | style: `Half-Eye Reading Glasses` | color in five strengths, `+1.00` to `+3.00` (`lens_strength`) |

Both are derivable, so the ceiling build holds about 150 SKUs of each, the unit the issue counts
in (a search lists one SKU per document). A derived style varies only what its title shows, so the
title holds one value: a frame's material and a reader's shape are attributes, kept from the
template. A prescription frame states its `frame_width`
(`Narrow`, `Medium`, `Wide`) and `lens_type: Prescription`. The build record's department is
`Health`, where a pharmacy sells reading glasses; it classifies the record only (brand pools,
rates), and the document's department is the path's top level. Their three invented brands are on
the scale roster (`range_ownership.SCALE`).

Both are drawn by `spectacles` (`type_specs/prescription_glasses.py`) in the textured style of
gen#1559: the pair stands in front of its open hard case, which every description names, both
shaded with gradients, with a gloss line on each lens and a shadow under the pair. Each picture
fills 64% of the product area. `rim="half"` draws a half-eye reader: a shallow lens under a bar.

![A cat-eye prescription frame and a round reading pair](../images/eyewear-glasses-1520.png)

**Still to come in gen#1520.** Men's and kids' sunglasses, to about 200 sunglasses SKUs.

`tests/test_eyewear_paths_1520.py` pins it: every pair at each primary path carries its Eyewear
path, the primary first; no other retail product gains a path; in the golden catalog only the
protective glasses are filed twice. `tests/test_racket_sports_eyewear_1520.py` pins the racket
sports glasses: about 60 pairs, every one under Sports eyewear, the work-rated ones and only they
at both protective places. `tests/test_glasses_1520.py` pins the
prescription and reading glasses: about 150 SKUs each, one path each, five strengths per reading
pair, every template SKU textured over half the product area, and each frame shape and rim
drawn as its own pair.
