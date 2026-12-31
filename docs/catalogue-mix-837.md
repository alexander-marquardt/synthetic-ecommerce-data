# The catalogue's 500K mix, by department (gen#837)

The maintainer set the target on 2026-11-11: about 500K SKUs across the combined catalogue, grown
mostly in the everyday departments that general retailers carry. He wanted no more industrial
products except home hardware and DIY ("most people relate to retail more than industrial").
This page is the survey that gen#837 asks for first (its Done-when 1). It holds today's count
per department, the categories the retailers carry that the catalogue lacks or has only thinly,
and a target per department. Each family issue (gen#837 Done-when 2) grows one row, and the
row's `Family issue` column names it. The sized release build (Done-when 3 to 5) is measured
against the `Target` column: see [The measured catalogue](#the-measured-catalogue-done-when-4-and-5). `tests/test_catalogue_mix_837.py` checks the table: it sums to about 500K and
every department it names is on `core/departments.py`'s list or marked `new`, and every row that
grows names its own family issue.

## Today

Measured on 2026-11-12 with a `terms` aggregation on `department` over the served index
`catalog_combined_2026-11-11-2028`: 394,766 SKUs. Retail holds 262,770 and industrial 131,996.
Apparel makes up 211,902 of them (Womens 163,904 and Mens 47,998), and lingerie and bras alone
make up 152,848. Six everyday departments hold under 3K each.

## What the retailers carry

These are the top-level departments on the public sites, read on 2026-11-12. Target's came from
its "shop all categories" page. Walmart's, Amazon's and El Corte Inglés's came from their menus,
because their sites refuse an automated fetch.

- **Target:** Clothing, Shoes & Accessories; Home, Garden & Tools; Baby & Kids; Electronics &
  Video Games; School, Office & Art Supplies; Toys & Gifts; Sports & Outdoors; Books, Music &
  Movies; Beauty & Personal Care; Health, Wellness & Pharmacy; Household Essentials; Pets;
  Grocery; Celebrations & Holidays.
- **Walmart:** Grocery; Electronics; Beauty; Pets; Sports & Outdoors; Household Essentials; Patio
  & Garden; Home Improvement; Auto & Tires; Baby; Home; Fashion; Toys; Health & Wellness.
- **Amazon (US):** among them Appliances; Arts, Crafts & Sewing; Automotive Parts & Accessories;
  Baby; Beauty & Personal Care; Cell Phones & Accessories; Clothing, Shoes & Jewelry; Computers;
  Electronics; Garden & Outdoor; Grocery & Gourmet Food; Health, Household & Baby Care; Home &
  Kitchen; Luggage & Travel Gear; Office Products; Pet Supplies; Smart Home; Sports & Outdoors;
  Tools & Home Improvement; Toys & Games; Video Games.
- **El Corte Inglés:** among them Moda (women, men, kids); Electrodomésticos (appliances);
  Electrónica; Perfumería y parafarmacia (beauty and over-the-counter health); Libros y papelería
  (books and stationery); Bricolaje y jardín (DIY and garden); Mascotas (pets); Juguetes (toys);
  Deportes (sports); Supermercado (grocery); Bebé (baby).

All four carry pets, baby gear, household essentials, health, and office and school supplies.
The catalogue has no department for pets, health, office and school, or automotive. It carries
baby only as clothing (Kids > Baby, 1,226), and household essentials only as cleaning sprays
and detergents.

## Counts added by the gap issues

The gap issues of 2026-11-21 each grow one family of types the retailers carry and the catalogue
lacked or held thinly. Each records here the SKUs it added per type, measured on the ceiling build
(`retail_figures.ceiling()`, seed 0) in the pull request that adds them. The table sits above the
mix so that `tests/test_catalogue_mix_837.py` reads the mix alone.

gen#1113's rows are measured on main bc63a4e0, after its four cuts merged (#1168, #1224, #1265,
#1269). They take the Womens, Mens and Kids jewellery and watch range from 367 SKUs to 2,700
(+2,333); its Fitness Band (36), Watch (8) and Earrings (4) did not grow.
`tests/test_retail_jewellery_range_1113.py` holds each row against the build.

gen#1093's rows are the wands-inspired products: one product of our own per picture of the WANDS
persona's pinned manifest, in each of the 28 drawn types
([every type](retail-prototype/picture-products-every-type-1093.md#the-products-ship-in-the-retail-build)).
The 13,373 pictures make 11,191 products and 12,282 SKUs: Home 11,166 SKUs, Office
& School 641 and Garden 475. Pictures that would make one product of one brand are one product in
each of their colors. The build grows from 38,339 records and 384,634 SKUs to 49,517 and 396,805
(+12,171 SKUs): some derived styles are drawn again so as not to read as one of the new
products, which takes 111 SKUs. `tests/test_picture_products_ship_1093.py` holds each row against
the build.

| Issue | Department | Type | SKUs added |
|---|---|---|---:|
| gen#1112 (slice 1) | Health | Sanitary Pads | 299 |
| gen#1112 (slice 1) | Health | Tampons | 212 |
| gen#1112 (slice 1) | Health | Panty Liners | 128 |
| gen#1112 (slice 2) | Beauty | Cotton Pads | 121 |
| gen#1112 (slice 2) | Beauty | Cotton Buds | 84 |
| gen#1112 (slice 2) | Beauty | Cotton Wool | 55 |
| gen#1112 (slice 3) | Beauty | Deodorant (417 to 849) | 432 |
| gen#1112 (slice 3) | Beauty | Shower Gel (body wash, 292 to 763) | 471 |
| gen#1112 (slice 3) | Beauty | Razor Cartridges | 150 |
| gen#1112 (slice 3) | Beauty | Shave Gel | 222 |
| gen#1114 (bags) | Clothing | Crossbody Bag | 452 |
| gen#1114 (bags) | Clothing | Shoulder Bag | 310 |
| gen#1114 (bags) | Clothing | Clutch Bag | 173 |
| gen#1114 (bags) | Clothing | Belt Bag | 227 |
| gen#1114 (bags) | Clothing | Messenger Bag | 440 |
| gen#1114 (bags) | Clothing | Laptop Bag | 663 |
| gen#1114 (bags) | Clothing | Card Holder | 261 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Yarn | 339 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Fabric | 210 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Sewing Thread | 141 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Sewing Pins | 104 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Knitting Needles | 99 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Crochet Hook | 72 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Sewing Needles | 48 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Embroidery Kit | 45 |
| gen#1118 (sewing, cuts 1 to 3) | Office & school | Sewing Machine | 44 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Pendant | 492 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Watch Strap | 468 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Analog Watch (63 to 336) | 273 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Digital Watch (38 to 170) | 132 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Charm | 128 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Bangle | 123 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Anklet | 112 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Jewellery Set | 110 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Brooch | 89 |
| gen#1113 (jewellery, cuts 1 to 4) | Kids | Kids Watch | 74 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Jewellery Box | 64 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Ring (83 to 140) | 57 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Stud Earrings | 54 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Bracelet (58 to 102) | 44 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Cufflinks | 36 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Necklace (47 to 80) | 33 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Hoop Earrings (15 to 37) | 22 |
| gen#1113 (jewellery, cuts 1 to 4) | Clothing | Drop Earrings (15 to 37) | 22 |
| gen#1093 (wands-inspired) | Home | Rug | 1714 |
| gen#1093 (wands-inspired) | Home | Desk | 959 |
| gen#1093 (wands-inspired) | Home | Bar Stool | 905 |
| gen#1093 (wands-inspired) | Home | Sofa | 795 |
| gen#1093 (wands-inspired) | Home | Tile | 703 |
| gen#1093 (wands-inspired) | Home | Vanity Unit | 670 |
| gen#1093 (wands-inspired) | Home | Wall Art | 658 |
| gen#1093 (wands-inspired) | Home | Chest of Drawers | 644 |
| gen#1093 (wands-inspired) | Office & School | Office Chair | 641 |
| gen#1093 (wands-inspired) | Home | TV Unit | 464 |
| gen#1093 (wands-inspired) | Home | Decorative Accessory | 344 |
| gen#1093 (wands-inspired) | Home | Wall Shelf | 275 |
| gen#1093 (wands-inspired) | Home | Kitchen Island | 273 |
| gen#1093 (wands-inspired) | Home | Bookcase | 266 |
| gen#1093 (wands-inspired) | Garden | Garden Statue | 263 |
| gen#1093 (wands-inspired) | Home | Shoe Storage | 261 |
| gen#1093 (wands-inspired) | Home | Faucet | 240 |
| gen#1093 (wands-inspired) | Home | Cabinet Hardware | 234 |
| gen#1093 (wands-inspired) | Home | Bathroom Storage | 233 |
| gen#1093 (wands-inspired) | Home | Storage Cabinet | 233 |
| gen#1093 (wands-inspired) | Home | Vanity Light | 227 |
| gen#1093 (wands-inspired) | Home | Artificial Flowers | 217 |
| gen#1093 (wands-inspired) | Garden | Water Feature | 212 |
| gen#1093 (wands-inspired) | Home | Sideboard | 203 |
| gen#1093 (wands-inspired) | Home | Storage Canister | 194 |
| gen#1093 (wands-inspired) | Home | Drinks Cabinet | 193 |
| gen#1093 (wands-inspired) | Home | Bench | 185 |
| gen#1093 (wands-inspired) | Home | Wardrobe | 76 |

## The mix

`Domain` is the generator domain that builds the department. `Status` is `existing` for a
department on `core/departments.py`'s list, and `new` for one that the department's family issue
adds to that list. `Today` is the 2026-11-12 count. `Family issue` is the issue that grows the
row; each one carries `Depends-On: alexander-marquardt/synthetic-ecommerce-data#949`, so none
starts before the build stops crashing at larger sizes. A row that does not grow names `none`.

| Department | Domain | Status | Today | Target | Growth | Family issue | Add first: what the retailers carry and the catalogue lacks or has thinly |
|---|---|---|---:|---:|---:|---|---|
| Electronics | retail | existing | 1,166 | 14,000 | 12,834 | gen#956 | headphones and speakers (23 earbuds today), TVs by size and soundbars, smart home (plugs, bulbs, doorbell cameras), video-game controllers and headsets, printers and ink, wearables, power banks, webcams |
| Beauty | retail | existing | 2,589 | 14,000 | 11,411 | gen#957 | hair care (slice 1: dryers, straighteners, hairbrushes, wider shampoo and conditioner, [beauty-hair-957.md](retail-prototype/beauty-hair-957.md)), oral care and shaving (slice 2: toothbrushes, toothpaste, razors, wider aftershave, [beauty-oral-shave-957.md](retail-prototype/beauty-oral-shave-957.md)), skincare, deodorant and nails (slice 3: facial cleansers, deodorants, nail polish, [beauty-skin-nails-957.md](retail-prototype/beauty-skin-nails-957.md)), grooming, serums, eye make-up (26 today), fragrance (82 today) |
| Sports & outdoors | retail | existing | 1,093 | 11,000 | 9,907 | gen#959 | fishing, golf, cardio machines and weights, team-sport balls and gear, racket sports, hiking packs, coolers and bottles, bike lights and locks, winter sports |
| Toys | retail | existing | 1,464 | 11,000 | 9,536 | gen#960 | board games and puzzles (derivable since slice 1 of gen#960: `docs/retail-prototype/toys-960.md`), action figures, dolls in depth, building sets (89 today), arts and crafts (38 today), remote-control vehicles, learning toys, trampolines and swings |
| Garden | retail | existing | 827 | 9,000 | 8,173 | gen#961 | patio furniture in depth, planters and pots, hand tools, seeds and bulbs, outdoor lighting, soil and compost, weed and pest control, bird care, grill accessories |
| Cleaning | retail | existing | 835 | 9,000 | 8,165 | gen#962 | paper towels, toilet paper and tissues, trash bags, food storage (foil, wrap, zip bags), sponges and cloths, dishwasher tablets, laundry pods and stain removers, light bulbs and batteries |
| Home | retail | existing | 14,059 | 25,000 | 10,941 | gen#963 | small kitchen appliances (coffee makers, kettles, toasters, air fryers, blenders), cookware and bakeware, storage and organization (344 today), sheets and pillows, rugs, curtains and blinds, mirrors and wall art, desks, bookcases, beds and mattresses, vacuums, fans and heaters |
| Food & drink | retail | existing | 12,265 | 17,000 | 4,735 | gen#964 | coffee, cereal, rice and grains, herbs and spices, canned and international foods, frozen meals, baking |
| Kids | retail | existing | 15,567 | 19,000 | 3,433 | gen#965 | baby gear under Kids > Baby: diapers and wipes, bottles, high chairs, strollers, car seats, cribs and baby monitors (derivable since slices 1 to 3 of gen#965: `docs/retail-prototype/baby-gear-965.md`) |
| Gifts | retail | existing | 1,003 | 3,000 | 1,997 | gen#966 | party supplies (balloons, party tableware), seasonal decorations (Christmas, Halloween), gift wrap and cards in depth |
| Pets | retail | existing | 0 | 7,000 | 7,000 | gen#967 | dog and cat food, treats, cat litter, toys, beds and crates, leashes and collars, grooming, aquarium and small-animal supplies |
| Health | retail | existing | 0 | 5,000 | 5,000 | gen#968 | vitamins and supplements, first aid, thermometers and blood-pressure monitors, eye care, incontinence, mobility aids; over-the-counter only, invented brands, no medical claims |
| Office & school | retail | existing | 0 | 4,500 | 4,500 | gen#969 | pens and pencils, paper and notebooks, binders and folders, backpacks, desk accessories, calculators, art supplies |
| Automotive | retail | existing | 0 | 2,000 | 2,000 | gen#970 | car wash and wax, wiper blades, motor oil and fluids, phone mounts, seat covers and floor mats, jump starters, tire inflators |
| Books | retail | existing | 0 | 1,500 | 1,500 | gen#1119 | invented titles in hardback, paperback and ebook: cookery, crafts, gardening, DIY, pets, children's, fiction and travel, with titles that collide with other departments, and a Barry Plotter series |
| Hardware | industrial | existing | 73,436 | 75,000 | 1,564 | gen#958 | home hardware only: picture hanging, hooks, wall anchors, door and cabinet knobs and hinges, shelf brackets, household fastener assortments |
| Tools | industrial | existing | 58,147 | 59,500 | 1,353 | gen#971 | homeowner tools only: tape measures, levels, utility knives, stud finders, household tool sets |
| Workshop & safety | industrial | existing | 413 | 413 | 0 | none | none |
| Womens | retail | existing | 163,904 | 163,904 | 0 | none | none |
| Mens | retail | existing | 47,998 | 47,998 | 0 | none | none |
| Eyewear | retail | existing | 0 | 0 | 0 | none | none: the prescription and reading glasses sit here (gen#1520, slice 3, after this record was measured); every other pair is filed here as a further path and counted in its own department |
| **Total** | | | **394,766** | **498,815** | **104,049** | | |

The new targets put 363,902 SKUs in retail and 134,913 in industrial. The growth is 104,049:
101,132 of it in retail and 2,917 in industrial home hardware and DIY. The thin departments come
first in the table, as the issue orders, and then the departments the catalogue lacks.

## Grown by family issues since

- gen#1117 (phones, part of Electronics): +1,204 SKUs over its 2026-11-21 count, in templates.
  Smartphone 265 to 653, Phone Case 89 to 637, Screen Protector 21 to 167, Charger 35 to 91,
  Cable 88 to 142, and Automotive's Phone Mount 52 to 64. See
  [retail-electronics.md](retail-electronics.md#the-phone-range-gen1117).

## The measured catalogue (Done-when 4 and 5)

`Measured` is the served Combined index `catalog_combined_2026-11-27-0141` (528,801 SKUs). The
catalogue load built it from main at the release sizes, `LARGE_BUILD_LINES` and
`RETAIL_RELEASE_SKUS` (gen#1297). `Before` is `catalog_combined_2026-11-11-1012` (394,664 SKUs),
the index served before the growth. Both columns come from a `terms` aggregation on `department`,
read on 2026-12-01. `Survey target` is the `Target` of [The mix](#the-mix).
`tests/test_catalogue_mix_837.py` checks that each column adds up to its total row, and that each
target is the mix's.

| Department | Survey target | Before | Measured | vs target |
|---|---:|---:|---:|---:|
| Womens | 163,904 | 163,808 | 166,838 | +1.8% |
| Hardware | 75,000 | 73,436 | 73,436 | -2.1% |
| Tools | 59,500 | 58,147 | 58,147 | -2.3% |
| Mens | 47,998 | 47,998 | 49,514 | +3.2% |
| Home | 25,000 | 14,059 | 38,944 | +55.8% |
| Kids | 19,000 | 15,567 | 20,113 | +5.9% |
| Electronics | 14,000 | 1,166 | 16,767 | +19.8% |
| Food & drink | 17,000 | 12,259 | 16,271 | -4.3% |
| Beauty | 14,000 | 2,589 | 16,068 | +14.8% |
| Sports & outdoors | 11,000 | 1,093 | 12,374 | +12.5% |
| Toys | 11,000 | 1,464 | 12,283 | +11.7% |
| Garden | 9,000 | 827 | 11,829 | +31.4% |
| Cleaning | 9,000 | 835 | 9,186 | +2.1% |
| Pets | 7,000 | 0 | 7,443 | +6.3% |
| Office & school | 4,500 | 0 | 6,568 | +46.0% |
| Health | 5,000 | 0 | 6,128 | +22.6% |
| Gifts | 3,000 | 1,003 | 2,902 | -3.3% |
| Automotive | 2,000 | 0 | 2,113 | +5.7% |
| Books | 1,500 | 0 | 1,464 | -2.4% |
| Workshop & safety | 413 | 413 | 413 | +0.0% |
| Eyewear | 0 | 0 | 0 | none |
| **Total** | **498,815** | **394,664** | **528,801** | **+5.8% vs 500K** |

The total is 528,801. That is 5.8% over 500K, and 3,801 SKUs past the top of the 5% band. The
catalogue is not cut, because the growth past the band is ruled work: the maintainer's ruling of
2026-11-21 filed the gap issues gen#1112 to gen#1120 when the catalogue already held 500,571
SKUs. The catalogue reaches the demo through the catalogue load from main, not through a
generator release. The 2026-11-25 ruling (agent-ops#3069) makes it a separate question whether
the generator publishes versioned releases. On a `v*` tag, `release.yaml` builds both halves at
the same named sizes.

### The demo on the larger catalogue

Boot and search below compare the two indices on the same code. A read-only Engine and Studio
of elastic/prism-retail-and-industrial de386f7, on prism bc634672, ran against the shared cluster
from alex-prism-agents-downsized on 2026-12-01. Only the Combined persona's `index:` changed: it
named each index directly. The runs on the two indices were interleaved. Smoke, perf and facet
latency come from other runs, on other code, named in each bullet.

- **Boot** did not change. The Engine took a median of 72 s from its first log line to
  `Application startup complete` on each index: 64.0, 69.0, 75.8 and 80.1 s on 394,664 SKUs, and
  67.7, 68.1, 72.7, 72.8 and 77.9 s on 528,801. Its reads of the catalogue take under 2 s of
  that.
- **Smoke** passes, with slow searches after. v3's demo check booted clean and passed all 8
  smoke searches each time. Before: record `20261111T110828`, prism 031b1b3a and
  retail-and-industrial a341085, on 394,664 SKUs on 2026-11-11; its `slow` list is empty. After:
  record `20261201T070742`, prism bc634672 and retail-and-industrial de386f7, on 528,801 SKUs on
  2026-12-01, 0 failures. Its `slow` list holds three "1/2 end mill" searches: grouped page 1 at
  614 ms and page 2 at 602 ms (budget 600), and ungrouped page 1 at 422 ms (budget 400).
- **Perf** held. Each record holds 480 policy-matched rows with 0 over budget. Before: record
  `20261114T192250`, prism 663f08a2, on `catalog_combined_2026-11-11-2028`, which is not the
  394,664-SKU `-1012` index that boot and search use. After: record `20261130T040846`, prism
  6a1814dc, on `catalog_combined_2026-11-27-0141` (gen#1297).
- **Facet latency** grew. In gen#1297's separate run, a five-facet aggregation over every
  document (terms on `department`, `brand`, `product_type` and `category_leaf`, plus stats on
  `price`, with the request cache off) had a median `took` of 99 ms before and 141 ms after.
- **Search `took`**, page 1, is the sum of `es_took_ms` over the page's requests, with debug on,
  as a median of 5 runs:

| Query | Mode | 394,664 SKUs: ms (matches) | 528,801 SKUs: ms (matches) |
|---|---|---:|---:|
| green hoodie | grouped | 359 | 517 |
| green hoodie | ungrouped | 60 (53) | 64 (53) |
| garden | grouped | 77 | 210 |
| garden | ungrouped | 48 (827) | 133 (10,000+) |
| blue running shoes | grouped | 356 | 297 |
| black leather boots | grouped | 198 | 178 |
| red dress | grouped | 128 | 129 |
| dress | grouped | 177 | 160 |
| set screws | grouped | 237 | 278 |
| 1/2 end mill | ungrouped | 417 (1,775) | 396 (1,775) |

Grouped "green hoodie" (359 to 517 ms), both modes of "garden" (48 to 133 ms and 77 to 210 ms)
and grouped "set screws" (237 to 278 ms) got slower. Only "garden" was measured with more
matches (827 to 10,000+); "green hoodie" matches 53 ungrouped on both indices, and the grouped
rows carry no match count, so these runs do not show the cause of the others. Done-when 5 asks
for a sev:2 issue when the demo gets worse, so the slowdown is filed as elastic/prism#17278 and
the catalogue is not cut. "1/2 end mill" ungrouped is the one row over its budget (400 ms
ungrouped, 600 ms grouped): 417 ms on 394,664 SKUs, and 396 ms, just under, on 528,801, in this
median of 5. The smoke run above had it over budget on 528,801 in both modes. It matches the same
1,775 documents on each index, so the growth does not cause it.

## Left out

- **Music, movies and video games.** All four retailers sell them, but each product is a named
  work, and a real one fails the non-copying audit. Books are in since gen#1119: an invented title
  carries attributes to filter on (format, author, publisher, genre, pages, publication year, age
  band), and its words collide with other departments, which is what the demo searches.
- **Prescription pharmacy and fresh perishables.** These go beyond what the demo searches today.
  Health stays over the counter. Live flowers and plants are the exception: the maintainer's
  ruling of 2026-11-21 lets them in, and gen#1115 adds cut flowers, letterbox flowers, house
  plants and plant food to Garden. At the ceiling build they hold 1,343 SKUs, against 5 bouquets
  before (+1,338): [retail-prototype/flowers-plants-1115.md](retail-prototype/flowers-plants-1115.md).
- **More apparel.** Womens and Mens hold 54% of the SKUs today and 43% at the target. That share
  is already above what a general retailer carries, so they do not grow.
