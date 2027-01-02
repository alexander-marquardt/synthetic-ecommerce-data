# The retail prototype: distractors, footwear, grocery, the output standard and the catalog at a size

The retail prototype is the retail domain now: its code is in
`src/synthetic_ecommerce_data/domains/retail/` (it was `prototypes/retail_drawings/` until
#125's first slice), imported as `synthetic_ecommerce_data.domains.retail`, and its tests are
under `tests/`. A script of it runs as a module, for example
`uv run python -m synthetic_ecommerce_data.domains.retail.scale --skus 20000`.

This page holds the retail prototype's reference sections, moved out of
[README.md](../README.md) verbatim (#240) because the README was over the file-size cap
(`scripts/file_size_cap.txt`). A feature's own section is a page in
[docs/retail-prototype/](retail-prototype/), not a heading here or in the README.

## Planted distractors (retail prototype)

The retail prototype in `src/synthetic_ecommerce_data/domains/retail/` plants ordinary products
that win a query's top results on text alone, so a demo can show what a policy
fixes. `distractors.py` holds the table; `distractors.check()` refuses a
distractor that cannot outrank the best intended product (BM25 over title plus
description). A class's *tail* is further products the query matches that need
not outrank. Every name is invented, the sportswear brand Knacks ([docs/retail-knacks.md](retail-knacks.md))
and the Electronics brands too (Grape Computer sells the GrapePhone; gen#720, [docs/retail-electronics.md](retail-electronics.md)), and the large
appliance brands are not an exception: Frostholm, Brimwell, Tavorne, Hollinmere, Cleavewick and
Lunden & Voss are invented, as the maintainer ruled for gen#334, and no real appliance maker is named.

Every product is drawn as its own kind: a bouquet as roses in a paper cone,
socks as socks, a bed as a bed. A generic shape (`box`, `box_wide`,
`round_produce`, `pouch`, `top`) is allowed only in the categories listed in
`HONEST_FOR` in `test_shape_honesty.py` (packaged food in a box, loose produce
as round produce). A style that uses one anywhere else fails that test, and the
failure names the row. A new kind gets its own shape in `kit_more.py`, whose
docstring lists every shape and its params.

A garment is drawn as the garment its leaf names (gen#447): `leaf_shapes.RULES` lists the leaves
(bomber, puffer, polo, long sleeve, shirt dress, cargo trousers, pyjama shorts, knee boots) with
the shape and parameters that draw them, `leaf_shapes.apply` sets them in `scale.templates()`
before the decoys clone their exemplars, and `test_shape_honesty.py` fails a template of a listed
leaf drawn another way. A "Checked" or "Striped" title carries a gingham or stripe swatch, and a
"Boxers" decoy never clones a brief exemplar.

A title that names a part in a color ("Navy Bra with Red Band", "Grey Shirt with Blue Pocket")
draws that part in that color (gen#447): `named_parts.apply` reads "with <Color> <Part>" off an
apparel title and sets `drawing.detail` (a shoe's laces are its `lace` parameter), the class-1
decoy rows pick their part with `named_parts.trim_part` from `details.PARTS`, the parts the
shape can show, and `named_parts.violations` is what `test_shape_honesty.py` runs over every
apparel template. "Stitching" and "Piping" are too fine to see at thumbnail size, so no garment
title names them. A part a shape cannot show is added to `details.PARTS` with its geometry before
a title names it. A dress title's construction or pattern word (wrap, tiered, pinstripe, roses)
is drawn on the dress: [retail-dress-features.md](retail-dress-features.md) (gen#922).

`tests/test_retail_drawing_honesty.py` holds the ceiling build to the same rule:
the toilet cleaners draw as an angled-neck bottle or a hanging rim block (two units
for a twin pack, shapes in `kit_cleaning.py`), a `tub` only holds a tub of something,
a mug or cup draws as a `mug`, and a label is the title's product noun. The label
pairs not yet fixed are `LABEL_DEBT` there: it may only shrink. A changed drawing is a
new image digest, so the retail image bundle is re-released after the merge.

A mattress topper is drawn at its stated `depth` on its mattress, to one scale, and a mattress
protector as a fitted cover. Both are textured looks of `kit_textured_bedding`
([textured-looks-1559](retail-prototype/textured-looks-1559.md#bedding-towels-and-eyeliner-gen1191-slice-1)).

| Class | Query → intended | Distractors that outrank without a policy | Fixed by |
|---|---|---|---|
| Print, flavour and scent words | *lemon* → fresh lemons | lemons-print dress, a lemon-colored tee, lemons-print duvet cover, lemon cake, lemon shower gel, lemon cleaners | department or persona boost |
| Fruit words as prints and colors | *oranges* → fresh oranges | orange graphic tee, a bright orange tee, oranges-print tea towels, orange graphic mug | department or persona boost |
| Complements and accessories | *jeans* → a pair of jeans | jeans belt, denim jacket, jeans hanger, a jeans & tee set | category intent; product-type demotion |
| Bedding types | *duvet* → a duvet | duvet covers, duvet sets (one a kids' dinosaurs print) | type-exact intent |
| Motif words on kids' clothes | *dinosaur* → a dinosaur toy | kids' dinosaur graphic tee and sweatshirt, kids' dinosaurs-print pyjamas | department boost: Toys |
| Complements and accessories | *boots* → a pair of boots | car boot organiser, boot polish & brush kit, welly boot socks | category intent: Boots; product-type demotion; department boost |
| Gift words on gift-packed products | *gift bag* → a gift bag (gift wrap) | 3 beauty bundles named "... Gift Bag", a wash bag, a make-up bag with a gift badge, a hospital bag kit, 2 gift sets "with Limited Edition ... Bag", a travel and a summer bag set; tail: 2 wallet gift sets, 2 hampers, 2 letterbox gifts, a plant "in Hessian Gift Bag", a "Gift Boxed" keyring | category boost: Gift Wrap |

The print distractors come from the print range (`prints.py`), whose titles
follow one naming rule: the motif's noun is singular iff one copy is drawn. A
placement graphic draws one (*Wrench Graphic Tee*); a scatter (3 to 6 copies
per repeat) or an all-over half-drop says the plural (*Wrenches Print Tee*,
*Oranges Print Tea Towels*). One field, the print's count, drives the drawing,
the title and the `motif_count` attribute; `motif` is always the singular lemma.
Every fruit and tool motif is sold in both numbers, and no category path is
more than 25% prints.

The real gift bag (one product, `GFT-KRAFT`, whose nine SKUs are three sizes
of three prints) says *bag* once and never *gift*: the word lives only in its
category. `corpus(duplicate_listing=True)`
(or `build_preview4.py --duplicate-listing --ndjson PATH`) publishes one
product id a second time under another category, which a search shows twice
unless it collapses on `product_id`.

### Footwear

`footwear_rows.py` holds fifty-six shoe styles (thirty-four women's, fourteen men's,
eight kids'), one document per style with its color x width x size SKUs
nested. A size is three fields, `size_uk`, `size_eu` and `size_us`, read from
one chart row of the audience, so they never disagree. The charts are core's
(`src/synthetic_ecommerce_data/core/size_charts.py`, gen#125): a size system is a fact about
the world, so a domain reads a chart and never builds one, and `check_catalog` refuses a variant
that states `size_eu` or `size_us` without the other two, or three values that are no row of a
core chart. A lone `size_uk` (a dress's `12`, a bra's `32B`) is a size in one system and passes
(the 2026-11-20 ruling on gen#125). The export writes no bare `size`: each build row's `size`
goes under its size system's key, `size_letter` (`M`, `L/XL`), `size_age` (`3-4 Yrs`,
`0-3 Mths`), `size_uk` or `size_towel` (`Bath Sheet`), and a value that is no size system under
`dimensions` (`5 x 7 in`), `pack_size` (a Food & drink or Beauty `150g`), `capacity_volume`
(`0.5 L`) or a measured `item_height`, `item_width` or `diameter` in centimetres (a plant's
`60 cm`; a Home length reads the row's `item_*` and `shape` to say which). A shape no row names stops the
export, never guessed: `domains/retail/size_systems.py`. Half sizes exist only
where a shoe is cut in them, and a wide fit only in the sizes it names. A ring's UK
letter and US number are other kinds of value, so they sit under `ring_size_uk` and
`ring_size_us` (gen#249), never these keys. Each
color names its upper material, which both the `upper_material` facet and the
drawing read. The style lists each material once, in its own Title Case `upper_material`
entry (`Leather`, `Suede`, `Patent`; gen#472), never one joined string, and each SKU names its
own material in the same case. The key stays a shoe's own: it does not join the `fabric`
facet, whose marker reads `fabric` only (gen#187). `kit_footwear.py` draws the shoe from the side in twenty-five
kinds (court, kitten and block heels, ballet pumps, loafers, brogues,
trainers, running shoes, slippers, sandals, ankle, Chelsea, chukka, knee-high,
walking and safety boots, wellies, and since gen#216 plimsolls, clogs, wedges,
espadrilles, platform trainers, mules, jelly shoes and barefoot shoes), with the
material's texture and the closure. Each of the eight newer kinds has variant
axes that are drawing params read from the attribute they draw (`kit_footwear.AXES`:
a wedge's `heel` in mm, a platform trainer's `platform`, a clog's `strap` and
`body`, a mule's `heel` and `toe`, an espadrille's `heel`, a jelly shoe's `style`
and `glitter`, a barefoot shoe's `sole`), so two styles that differ on one draw
differently. The platform trainer's product type is `Platform Trainers` but its category
leaf is `Platform Shoes`, on purpose: beside `Trainers` the leaf breaks the head-noun rule,
and nested under `Trainers` it would make a leaf a parent. The 26 shoe types are type specs
(`type_specs/<key>.py`, one `footwear_spec(key, product_type)` each, gen#427), not lines of a
registry list: a `FootwearRow(Row)` holds a `FootwearStyle`, takes its fields from it and answers
`skus()` and `doc()` with the style's own, as `LRow` does for a third SKU axis, so the style data,
the size charts and the `scale` derivation stay where they were. The shoe-care products (Shoe Care
Kit, Shoe Laces, Shoe Polish) are not shoes and stay on the list. The growth round 4 and Knacks
shoes are built by their own modules. The brogues and loafers sit
under `Mens > Shoes > Formal shoes` and `Womens > Shoes > Formal shoes` (gen#606), so a spelling of
"dress shoes" or "smart shoes" has one node to point at; product ids, titles and drawings do not
move. The node is chosen by gender in `footwear_rows.nodes_of`. The women's court shoes are in that
node as well, as a second path of their own (see "A product at several category paths"): `Heels`
stays its own group with all its types, and block and kitten heels stay under it alone. The boots row above is checked over the round 4 corpus plus
footwear (`footwear_rows.catalog()`). Footwear is not in the Elasticsearch
proof corpus. In the scaled build every shoe, planted and decoy rows too, is sold in UK sizes and
colors: [retail-prototype/shoe-sizes-colors-935.md](retail-prototype/shoe-sizes-colors-935.md).

### Grocery

`grocery.py` (data in `grocery_rows.py` and `grocery_families.py`, gen#154) builds Food & Drink styles
whose SKUs are flavor x pack size: `python3 -m synthetic_ecommerce_data.domains.retail.grocery
--skus 10000 --out DIR` writes `nested.jsonl` and `flat.jsonl`, both in the output
standard. Its styles, SKUs and each family's share are `templates.grocery` and
`grocery_families` in `retail_figures.figures()` (below); it covers the food leaves, plus a
kitchen-cleaner leaf and a body-lotion leaf for the overlaps. Each SKU states
`contains` and `may_contain` over seven allergens (peanuts, tree nuts,
milk, gluten, soy, egg, fish), its `dietary` labels (Vegan, Vegetarian, Gluten Free,
Dairy Free, Nut Free, Organic, Halal, Kosher), `pack_size`, `units_per_pack` and its net weight or volume.

Halal and Kosher are certifications of a product line, not facts of its allergens (gen#1131).
Each one is drawn once per product, from its id, at its category's share in
`grocery_model.CERTIFICATION`, and every other category holds neither. The shares (Halal / Kosher) are:
Fresh and Packaged Meat 30% / 15%, Fish 20% / 25%, Ready Meals and Pizza 20% / 10%, and
Chocolate and Sweets 25% / 30%. A variant keeps a certification only when it passes the rules:
no Halal on pork (the `p` flavour flag) or on alcohol (a drink, or an ingredient that names one);
no Kosher on pork, shellfish (the `s` flag) or meat with milk. `p` and `s` each imply `x`.
`tests/test_grocery_halal_kosher_1131.py` pins each rule over every SKU. The 14 cohort shoppers
who buy them, and their seeded purchases, are written by `shoppers.py`:
[retail-prototype/shoppers-1131.md](retail-prototype/shoppers-1131.md).
Amish Oats, a made-up brand whose name holds an ingredient of all it sells (#1380):
[retail-prototype/amish-oats-1380.md](retail-prototype/amish-oats-1380.md). Cotton, a made-up
plant-milk brand that is a fabric value and never holds the fabric (#1380):
[retail-prototype/cotton-plant-milk-1380.md](retail-prototype/cotton-plant-milk-1380.md).
Goga Cola and Schlepsi Cola, two made-up cola brands in the soft drinks (#1462):
[retail-prototype/cola-brands-1462.md](retail-prototype/cola-brands-1462.md).

Soups, dips and sandwiches, the three largest gaps against Open Food Facts (#1517):
[retail-prototype/lunch-gaps-1517.md](retail-prototype/lunch-gaps-1517.md).
Fresh peppers by color, in a Peppers category under Fresh Vegetables (#1512):
[retail-prototype/peppers-by-color-1512.md](retail-prototype/peppers-by-color-1512.md).

Bottled water, iced tea, energy drinks, kombucha and flavored milk, the next group (#1517):
[retail-prototype/drinks-gaps-1517.md](retail-prototype/drinks-gaps-1517.md).

Eggs, cream, pastries, bagels, flatbreads, prepared salads and burgers, the third group (#1517):
[retail-prototype/bakery-chilled-gaps-1517.md](retail-prototype/bakery-chilled-gaps-1517.md).

Crackers, tortilla chips, dried fruit, jerky, protein bars and protein powder (#1517):
[retail-prototype/snack-gaps-1517.md](retail-prototype/snack-gaps-1517.md).

Pies beside Cakes, apple pies among them, so `apple pie` names two categories (#1460):
[retail-prototype/pies-1460.md](retail-prototype/pies-1460.md).

The 50K tier (gen#376): a build of more than the 10K target is the tier, `python3 -m synthetic_ecommerce_data.domains.retail.grocery --skus 50000 --out DIR`. A title is a range name plus a
flavor, so the 10K build's range names ran out for a family at this size and it stopped short
of its budget. The tier adds range names (`grocery_rows.TIER_LINES`) and new invented brands per
family group (`grocery_rows.TIER_BRANDS`; each has an `OWNERS` entry and a `house_styles` row
with its own mark, in `grocery_brand_styles.py`), shares the target over every family (depth
families too, so the total is the target) and draws from a stream of its own, so
`grocery.build()` and any build of the target or fewer read none of it and no 10K style, id or
draw moves. The tier's styles, SKUs, brands and each family's share are `grocery_tier_50k` in
`retail_figures.figures()` (and in the derived `golden-retail/stats.json`);
`tests/test_grocery_50k_tier_376.py` holds them.

Two in three food or drink titles lead with their brand (#665), the way a supermarket listing
does: "Hollin Finest Slow Cooked Strawberry Jam"; the rest keep the model alone ("Finest Slow
Cooked Strawberry Jam"), a seeded mixture (`line_grammar.brand_led`), and a decoy may be shorter than
the real products it competes with. Every food kind maps to a family in `line_grammar.FAMILIES`
(`pantry`, `drink`, `alcohol`), and each is a module of `line_grammar_families/` and the range word is a plain
model word (its `LEADS` and `GROCERY_LEADS`), then at most one style word of the kind (`STYLES`), then the
product: "Finest Greek Style Yogurt", "Prime Slow Fried Crisps". A style word is one a shelf label uses, it is
true of every flavor of its kind, and it states no fact a recipe would have to back. A food model carries no
number (#729). A brand past its style words stays distinct by its title's ending, an ingredient or a claim that
`food_title_words.true_words` reads from the style's label lists ("Finest Biscuits with Real Butter", "Prime
Oat Drink with No Added Sugar"): an ingredient is in every variant's list, a claim's refused words are in none,
and a word a flavor of the style already says stays out, as does one that names a flavor of the family ("Sea
Salt" on crisps). A family with no label list gains no ending, and neither does a planted decoy, which keeps the
short title its rank test reads. No coined
word and no place-like name stands in front. Each family's lead list is split in two, one half
for the grocery build and one for the scale build, so one range word belongs to one brand (#642).
The grocery build also
rejects a food style whose title is a near-twin (`grocery.NEAR_DUPLICATE_JACCARD`) of one it holds
in the same leaf. `tests/test_retail_scale.py` holds the brand-first and one-brand guards, and
`tests/test_food_titles_729.py` the model shape, the endings' truth and the product count.

Food SKUs also carry a top-level `ingredients` list (5 to 20 invented items on a
grocery-build SKU, in label order, never in conflict with `contains`, which names the allergens the
list holds a source of); the flat file carries each SKU's own list. A product's list is the base recipe all its flavors share, so it
may be shorter than 5. Fresh whole fruit and vegetables carry no list: the field is
optional. The foods the grocery build does not make (coffee pods, granola, baking, pasta, tea,
cakes, chips and more) have lists too, and a single-ingredient pack (a coffee pod, a rye flour) lists its one item:
[label-lists-1518.md](retail-prototype/label-lists-1518.md). A pizza is chilled and always contains gluten (a Vegan Garden style and a
Four Cheese style are pinned), and a honey jar is drawn with a Honey label.

At product level, `contains` and `may_contain` are the union over the product's
variants and `dietary` the intersection. There is no `free_from` field: "free from
peanuts" is a query (exclude peanuts from `contains`, and from `may_contain` when
strict), not data.

The flat file exposes four food facts as facets, because a hard filter can only
target a facet: `facets.ingredients` (the SKU's label list), `facets.contains` (the
allergens its ingredients name), `facets.may_contain` (factory traces) and
`facets.dietary` (pack claims: Vegan, Vegetarian, Gluten Free, Dairy Free, Nut Free, Organic, Halal, Kosher),
each a keyword list (`facets.ingredient_base` is the normalised head of each: [docs/retail-catalog-batch-1.md](retail-catalog-batch-1.md)). `contains`, `may_contain` and `dietary` are warnings and claims,
not description, so they stay out of the flat `text`: a "peanut" query cannot match a
product only through an allergen warning
(`tests/test_grocery_ingredients_154.py`). Open Food Facts (ODbL) inspired only the shape: the category
tree, the allergen and label model, and rough distributions. Every name is
invented.

The planted cases are:

- chocolate that contains peanuts, chocolate that may contain them, and chocolate
  that does neither (the "free from peanuts" query);
- Nut Free chocolate and Vegan chocolate;
- lemon, orange and mint as a food and as a cleaner scent;
- honey and coconut as a food and as a body milk scent;
- "lemon" and "honey" as a scent in dozens of SKUs, not one: lemon-scented dish soap, glass,
  floor, bathroom and laundry cleaners, hand wash and shower gel, and honey-scented hand wash
  and shower gel. Each carries `scent` as its own attribute (never a flavor) beside its
  product type, on the leaf the hand-written rows use, so a policy routes on the pair. These
  "depth" families are drawn from their own stream, so no core style moves
  (`tests/test_grocery_scent_depth_154.py`). Scent is the one key for it on every style
  (hand-written rows, decoys, body mist and talc included), never `fragrance`; a perfume keeps
  `fragrance_family`, a different fact (`tests/test_scent_one_key_273.py`);
- each sense of lemon, orange, lime, mint, vanilla, honey, coconut, almond and cherry (a plural
  counts: "Cherries") holds at least `collision_words.TARGET` styles, as a food (title, `flavor` or `variety`) and as
  a scent outside Food & Drink. `collision_words.count` measures it and `retail_figures.py`
  writes it to `golden-retail/stats.json` as `collision_words`
  (`tests/test_collision_word_depth_273.py`);
- milk as dairy milk, milk chocolate and a body milk;
- the failure class "oranges" (`tests/test_grocery_beer_oranges_161.py`): the leaf
  `Food & Drink > Fruit & Vegetables > Fresh Fruit > Citrus Fruit > Oranges` holds oranges,
  blood oranges, orange segments and easy peelers (no "orange" in the title: a type match),
  while a chocolate orange, a cranberry & orange panettone, orange shortbread, orange
  drinking chocolate, chocolate & orange cookies, a marmalade and a juice carry the word
  in other categories; Lemons and Apples have bare-noun leaves too (no banana: the kit has
  no banana to draw);
- the failure class "beer": `Food & Drink > Beer, Wine & Spirits > Beer` with five leaves
  (Lager, Pale Ale, Sour Beer, Fruit Beer, Alcohol Free). Every beer has an `abv`
  attribute and a volume in ml, about half the titles end in the strength (" 4.8%"), a
  lager need not say "beer", and every beer contains gluten. The word is also a ginger or
  root beer (soft drinks), a beer battered haddock or cod (frozen, gluten, not
  vegetarian), a malted beer loaf, a cider vinegar and a wine gum;
- one category path per product, and one path per leaf label: `category_path` and
  `category_leaf` are the retailer's breadcrumb (the `grocery_rows` docstring has the rule),
  so a category route reaches all of a leaf's products; honey is its own leaf, not Jam
  (`tests/test_one_path_per_leaf_330.py`; Open Food Facts names the nodes, no tag is copied).

`tests/test_grocery_154.py` pins each case. The new pack shapes are `bar`, `bag`,
`butter_block` (a foil-wrapped block), `lidded_tub` (ice cream, a spread),
`pizza` (a round pie on a card under film), `fish_bag` (frozen battered fish: a flat
pillow bag with fillets on the front, `tests/test_battered_fish_drawn_610.py`), in
`kit_grocery.py`; the biscuit families (`BIS`, `ORB`) draw a `sleeve` (a flow-wrapped
packet on its side, crimped at both ends), in `kit_biscuits.py`
(`tests/test_biscuit_sleeve_608.py`); and `chocolate_box`
(an opened gift box, its lid with a ribbon standing behind it, the chocolates in their
paper cups on the tray, in `kit_chocolate.py`; a 150g box draws itself smaller than a 400g
one; `tests/test_chocolate_box_drawn_609.py`, the flat box it replaced is
`docs/images/chocolate-box-drawn-609.svg`); the chocolate bars and multipacks draw a
`chocolate_bar` (an opened, glossy bar or a stack of a multipack's bars, its block the
chocolate it is made of), the sharing bags a `chocolate_bag` (a stand-up bag, its
buttons or bites in a window and spilled in front), hot chocolate a `hot_chocolate` (a
lidded tub, a mug of glossy cocoa in front) and the chocolate orange a `chocolate_orange` (a
ball of segments in its opened foil;
[chocolate-fill-1125](retail-prototype/chocolate-fill-1125.md)); costumes, masks, novelty
headbands and fake mustaches are lit and drawn in the material each states
([costume-texture-1550](retail-prototype/costume-texture-1550.md)); nuts, popcorn and coconut chips
draw a `snack_bag` (a foil bag, its contents in a window and spilled in front;
[nuts-popcorn-1515](retail-prototype/nuts-popcorn-1515.md)); sewing pins, sewing needles,
embroidery kits and fabric are lit and drawn in steel, felt, linen, floss and woven cloth
([sewing-texture-1550](retail-prototype/sewing-texture-1550.md)); books and spiral notebooks show their
page edges, a lit cover and a shaded spine or coil
([paper-goods-1548](retail-prototype/paper-goods-1548.md)); toilet paper is a soft embossed or
quilted roll, its last sheet loose ([toilet-paper-1547](retail-prototype/toilet-paper-1547.md));
fridges, freezers and dishwashers are drawn lit, in brushed steel or enamel
([large-appliances-1549](retail-prototype/large-appliances-1549.md)), as are hobs, built-in ovens
and range cookers ([cooking-appliances-1549](retail-prototype/cooking-appliances-1549.md)); tables,
chairs, bookcases,
wardrobes, mirrors, sofas, armchairs, footstools and sideboards fill their picture too
([furniture-fill-1214](retail-prototype/furniture-fill-1214.md)), chests of drawers and drinks
cabinets are drawn as lit, grained timber
([wood-furniture-1546](retail-prototype/wood-furniture-1546.md)), as do bar stools, office
chairs, TV units, shoe storage, wall shelves, storage cabinets, faucets, storage canisters,
bathroom storage, vanity units, artificial flowers, water features, decorative accessories, garden
statues, benches and vanity lights, wine, beer and soft drinks lit and shaded, and cooker hoods,
steam irons, vacuum cleaners, microwaves and kitchen islands, house plants, bouquets and plant food,
crossbody, shoulder, clutch, messenger, laptop and belt bags and card holders, and pliers, sewing
machines, knitting needles and crochet hooks
([home-furniture-fill-1372](retail-prototype/home-furniture-fill-1372.md)), curtains, blinds, duvets,
pillowcases and beach towels ([textured-linens-1191](retail-prototype/textured-linens-1191.md)), leggings, joggers,
shorts, tracksuits, skirts, men's pants, dresses, jeans and trousers
([clothes-fill-1189](retail-prototype/clothes-fill-1189.md)), swimwear and changing robes
([swimwear-1200](retail-prototype/swimwear-1200.md)), and hangers, laces, jump leads,
hook rails, pumps, coat stands, wash bags, cable grips, sofa covers, garment bags and throws
([goods-fill-1212](retail-prototype/goods-fill-1212.md)), T-shirts, celebration cakes, potted trees,
socks, sweatshirts, foundations, brogues, running shoes, lipsticks and gift bags
([textured-looks-1559](retail-prototype/textured-looks-1559.md)), coiled belts, co-ord sets, outfit
sets, packs of hangers and filled gift bags ([outfits-fill-1194](retail-prototype/outfits-fill-1194.md)), spirits, mead, olive oil, vinegar
and bottled sauce ([spirits-oils-fill-1196](retail-prototype/spirits-oils-fill-1196.md)),
each product sold as a pouch
([pouches-fill-1194](retail-prototype/pouches-fill-1194.md)), night lights, toy figures and toy
vehicles ([lights-figures-fill-1197](retail-prototype/lights-figures-fill-1197.md)), wall art, a painted canvas with a
shadow on the wall ([wall-art-1546](retail-prototype/wall-art-1546.md)), drill bit sets, cable ties and fridge
magnets, lit and in their own materials
([hardware-texture-1550](retail-prototype/hardware-texture-1550.md)), hiking backpacks,
coolers, insulated bottles, bike lights and locks, sleds, snowboards and ski goggles
([outdoor-fill-1202](retail-prototype/outdoor-fill-1202.md)), saucepans, frying pans, casseroles,
kitchen bins, storage boxes and baskets, laundry baskets, mops, clothes airers, plates, bowls,
cutlery, kitchen knives and utensils, glasses, chopping boards, colanders, brownie tins, tumblers,
tea cups, espresso cup sets, travel cups, sippy cups, measuring jugs and party cups
([tableware-fill-1208](retail-prototype/tableware-fill-1208.md)), toothbrushes, razors, toothpaste,
hairbrushes, hair straighteners, hair dryers, shampoo, conditioner, shower gel, shave gel,
razor cartridges, mascara, face primers, setting sprays, serums, face masks, body mists,
aftershaves, talc, sun creams, cotton buds, facial cleansers, deodorants, nail polish,
supplement bottles, plasters, first-aid kits, thermometers, blood-pressure monitors, eye drops,
walking sticks and tampons
([personal-care-fill-1207](retail-prototype/personal-care-fill-1207.md)), and desk,
pedestal, tower, ceiling and handheld fans, kettles, heaters, toasters, air fryers, coffee makers,
blenders, washing machines, tumble dryers, washer-dryers, fridge thermometers and anti-vibration mats
([appliance-fill-1211](retail-prototype/appliance-fill-1211.md)),
garden hoses, potted herbs, lawn mowers, robot mowers, grass trimmers and barbecues
([garden-fill-1201](retail-prototype/garden-fill-1201.md)),
yoga mats, kickboards, picnic blankets, camping lanterns, tennis rackets, camping chairs, swim
armbands, baseballs, resistance bands and swim caps
([camp-swim-fill-1202](retail-prototype/camp-swim-fill-1202.md)),
exercise bikes, weight plates, weight benches, basketballs, volleyballs, shin guards, hockey
sticks, pickleball paddles and table tennis bats
([fitness-fill-1202](retail-prototype/fitness-fill-1202.md)),
kites, marble runs, water guns, trading card products, ride-on toys, glue guns, caulking guns,
kitchen scales, dolls, wooden toys and remote-control vehicles
([toys-fill-1209](retail-prototype/toys-fill-1209.md)), board games, jigsaws, card games, role play
toys and gift cards, which are also lit and shaded
([games-1548](retail-prototype/games-1548.md)), learning toys and craft kits
([learning-crafts-1548](retail-prototype/learning-crafts-1548.md)), and
headphones, speakers, soundbars, gaming gear, power banks, webcams, smartwatches, smart home
devices, pens, pencils, calculators, school backpacks, desk organizers, printers, ink cartridges,
phones, computers, screens, cables, chargers and their accessories
([electronics-fill-1210](retail-prototype/electronics-fill-1210.md)), tablets, drawn with a live screen
([tablets-1549](retail-prototype/tablets-1549.md)), and clocks, artificial
flowers, decorative trays, door stops, floor lamps, desk lamps, ceiling lights and wall lights, lit
and shaded ([lighting-decor-fill-1205](retail-prototype/lighting-decor-fill-1205.md)). A type of any kit, a new one
included, fills half its product area or is a listed exception
([fill-floor-1373](retail-prototype/fill-floor-1373.md)). The build makes
one drawing per style, except the pizza: its `flavor` (the toppings) and
`pack_size` (the inches, so the diameter) are per-SKU drawing params, so a pizza
style draws one picture per flavour and size (`tests/test_pizza_drawn_604.py`;
the before and after is `docs/images/pizza-drawn-604.svg`). A pack's label is the
title's product noun (`grocery.pack_label`), and its panel also carries the range
name and a band of the style's flavor colors (`kit._panel` reads them from the
drawing's `line` and `chips` params). On a round container (`tin`, `bottle`, `jar`, and the
lidded `tub`) the label wraps round it: its top and bottom edges are arcs of the container's rim
ellipse (on the tin its own `A88,20` rim), and the tub's label leans in with its flared wall
(`kit._panel`'s `rim` and `lean`; `tests/test_round_labels_737.py`; the before and after is
`docs/images/round-labels-737.svg`). Flat packs keep the flat panel. The range-name text tells siblings of a family
apart; the flavor band is not seen by the picture gate (`scale.picture_key`).
The grocery styles are held to the honesty tests of the main catalog and to a
picture-sharing cap (`GROCERY_PICTURE_SHARING`).

Sleepsuits, bodysuits, puddlesuits, snowsuits, all-in-ones, baby blankets, nappy caddies and nursery
storage are drawn lit and shaded and fill half the product area
([baby-fill-1203](retail-prototype/baby-fill-1203.md)).

The grocery styles are also the LAST templates of the main retail build
(`scale.templates()`, so `scale.py`, `image_release.py --skus N` and the flat export
carry them: Food & Drink at grocery depth in the one catalog, their drawings in the
same image archive). A build under the other templates' SKUs (`templates.before_grocery`) is what it was.
No style is derived from a grocery style, whose allergen, dietary and ingredient facts
are its own. The main build's own Food & Drink styles (`templates.main_food`: honey, jam, tea, coffee,
chutney, ...) stay, since the failure classes and the proof corpus pin them; no title or
product id repeats between them and the grocery styles. The main build's one honey jar
(`PLT-HONBLS`) stays and is derived from no further; grocery plants the other honeys. The ceiling's styles, SKUs and images, Food & Drink's
share of them (by category tree) and the picture-sharing and near-duplicate rates are
`ceiling` and `near_duplicates` in `retail_figures.figures()`. The picture gate
(`scale.picture_sharing`, gen#1023) holds the share of products whose hero picture another
product of their leaf draws too, whatever the price and title: over the derivable styles
(`CEILING_PICTURE_SHARING`), over grocery (`GROCERY_PICTURE_SHARING`), and over the whole catalog
and each leaf (`tests/test_picture_sharing_1023.py`; a leaf over the leaf cap is in
`tests/picture_sharing_leaves.json` with its own cap, its reason and its fix).
The figures also report `wands_picture_sharing`: the share of the WANDS-manifest products
(`picture_products.ids()`) whose picture another product of their leaf draws. It is reported and
never capped, since Wayfair's products cannot be merged (gen#1023 item 6); the whole-catalog cap
still counts them.
`tests/test_retail_grocery_in_scale_154.py` pins it. A derived style whose leaf, hero picture,
brand and range (`scale.range_key`) an earlier derived style already holds is no product of its
own: `fold_variants.fold` makes it SKUs of that product when they differ only in plain values (a
feature, a design, a scent, a material; no unit, no color or size, and no key a derived style
keeps from its template, such as a suitcase's wheels, gen#1114). Each such value becomes an
option on every SKU and leaves the title and the description (a sentence that only said it goes),
the product attribute lists every value, and each SKU keeps its own style's price, so `price_min`
and `price_max` follow. A fold whose text would still name a value of the folded key, whose title
would read as another style of the leaf, or whose price would be its template's is not made. The
host's SKUs keep their ids (gen#626), so a larger build holds a smaller one's SKUs. About 450
styles fold into about 410 products at the ceiling (`tests/test_fold_variants_1023.py`).

Price varies between the SKUs of one product, where real ranges vary it (gen#1023, slice 2). A
derived style whose SKUs would all share one price is priced by variant (`sku_prices.vary`): a
color other than the hero costs more in a seeded share of cases, and a premium finish (gold,
brass, copper, chrome, patent, suede) always does; in Clothing and Lingerie & Nightwear, half the
styles with a run of four or more sizes charge more for the top quarter of the run (a numeric run
ranked by number; a waist ranks before an inside leg). A bra run (band and cup, `34DD`) charges
by cup, as real ranges price their fuller cups: the top quarter of its cups, in every band, so two
cups of one band never split around a cut; a run of one cup charges its top bands. Beauty shades and Food & Drink stay at one price, as real lines sell them.
SKUs that already differ in price keep their prices, and the hero color's smallest size takes no
premium, so the style's `price` (its cheapest SKU) is the one the build drew. `price_min` and
`price_max` follow the SKUs, and a reduced style's was-price sits above its dearest SKU. Authored
rows keep their authored prices. The ceiling's multi-SKU products whose SKUs share one price are
`ceiling.sku_prices` in `retail_figures.figures()`, held under a ratchet cap by
`tests/test_sku_prices_1023.py`.

**The retail totals are build output (gen#162, gen#536).** The build's measured totals (styles,
SKUs, per-department and per-grocery-family counts, the grocery attribute-value counts and the
near-duplicate rate) are measured from the tree by `retail_figures.figures()` (seed 0, every
template exhausted, once per test run) and not committed: `scripts/build_derived.py` writes them
to `golden-retail/stats.json` and `docs/figures.md` in the `derived` CI artifact. The tests read
them with `figures()` and `tests/test_retail_figures_162.py` refuses a test, this README or a
docstring that restates one, so a grocery or type PR has no file of totals to conflict on. The
invariants keep their own asserts: no twins in a family, every allergen derived from the
ingredients, the near-duplicate and picture-sharing caps.

### Observed failure classes 2 to 15, before and after on Elasticsearch

`real_classes.py` rebuilds thirteen query shapes observed by hand on a live
retail site (every name invented, the brands from `house_styles.py`). The
record model (`Style`, `Policy`, `ClassRow`, the closed lists) is in
`class_model.py` and the rows themselves are data in `class_rows.py` and `class_rows_apparel.py`. Its records
carry the fields a policy reads and a title never states: `product_type`,
`audience` (adult, kids, baby), `size_range` (regular, petite, tall, plus),
`neckline`, `pattern`, `leg_style`, a `was_price` on a sale item only,
popularity (`sold_last_5_days`, `bestseller_rank`) and a pooled `rating` and
`review_count`. The round 4 records above are unchanged and carry none of
them.

Every record, round 4's included, is one document per STYLE (the gen#125
ruling, built by `variants.product`): a product with a color selector and a
size selector. Every color x size combination the style is sold in is a SKU
nested in `skus`, with its own `sku` id (`<product_id>-<8 hex of its axes>`, gen#626: [stable ids](retail-sku-ids-626.md)), `color`,
size per size system, `price` and `in_stock`. No document carries a color
family (gen#186): it listed the same products as `color` under a second
facet, and grouping shades ("navy" covering Navy and Navy Check) is a PRISM
vocabulary group, which a merchandiser can see and change. The product's
`color_options` (one swatch per color: `color`, `hex`, `pattern`, `family`;
that `family` stays in the build, where the scaled catalog reads it to tell
styles apart, and is not exported) and `size_options` are derived from its SKUs, never authored, so they cannot
disagree with them; `sku_count` is the number of SKUs. Products = styles,
SKUs = nested rows: the crew-neck tee `PLT-CRWTEE` in Navy and White (S to XL)
and Heather Grey (S to L) is ONE product holding 11 SKUs. Rating, review count
and popularity are the style's: `sold_last_5_days` is the sales of every
color, summed. Legwear SKUs are color x waist x `inside_leg` with `in_stock`
per SKU, and jeans and trousers carry `rise`. Bedding SKUs are bed sizes whose
label carries the dimension ("Double (4 ft 6)"), each with its own price.
Beauty shades are the SKU colors of one product with `unit_size` in g or ml ([net volumes](retail-net-volume.md)).
`price_min` and `price_max` come from the SKUs, and `price` is the cheapest
SKU. `size_range` is a list; for legwear it is derived from the in-stock lengths
(Extra Short and Short/Petite give `petite`), never declared, so the flat
`size_range` filter of class 6 means "has an in-stock petite SKU".

Every class doc also carries the tile signals: `promotion` (a was-price gives
"On sale"; see below), `discount_pct` (derived, sale docs only),
`trending`, `online_only`, a `brand_owner` (own or third party; a brand has one
owner in every row, an own-label name `own` and an independent maker's name
`third_party`, pinned by
`test_every_brand_has_exactly_one_owner_across_the_templates_and_the_ceiling`; third-party
brands lead the offers, some with a `sub_collection` label such as "The
Active Edit"), and `badges` in one order (Bestseller for the top 15,
Trending, Online Only). Every doc has a full `category_path` of clean shopper
terms (at least three levels, no merchandising bucket such as Sale or Petite,
no leaf that is also a parent, one depth per node name) and its
`category_leaf`; the index adds `category_path_joined`, every ancestor joined
with "/", so a policy can route to a node. A product filed at several paths (the mugs, the court shoes) also
carries `category_paths`, all its paths with the primary first (see "A product at several
category paths"). Food and furniture are colorless
(no color facet, no swatches); beer carries `abv` as an attribute; beds carry
nested SKUs from the shared five-size bed vocabulary with `width_cm` and
`length_cm`. The SKUs of a metal good (jewellery, watches, lighting, tech)
carry a `finish` equal to their color (Rose Gold, Yellow Gold, White Gold,
Silver).

Classes 10 to 12 are fixed by a route: the node's docs are recalled even when
their text misses (an easy peeler that never says "orange") and boosted.
Class 13 (mild) filters one in-stock nested SKU on `bed_size`. Class 14 reads
"rose gold" as ONE color value, as a color vocabulary filled by a terms
aggregation over the color field holds it, and filters one in-stock nested
SKU on it: rose bouquets with gold foliage and gold-plated rose quartz drop
out.

A color filter or facet goes through the nested SKUs: a product matches when
at least one in-stock SKU has the color, and the facet counts products
(`reverse_nested`), not SKUs. `es_proof.py` also runs the ruling's color
search (`real_classes.COLOR_QUERY`, "tee" with color Navy) and records it under
`color_search` in the proof. The nested filter returns each matching tee
once, and its `inner_hits` name exactly that tee's in-stock Navy SKUs, so a UI
can preselect Navy and show its swatch. The plain text query also finds tees,
but its response names no SKU: nothing to preselect. Since the print range
(`prints.py`) added its men's and women's tees, "tee" matches ten products
with a Navy SKU, the ruling's `PLT-CRWTEE` among them: the facet over
the result reads (SKUs / products) Navy 48 / 10, White 9 / 2, Grey 5 / 1, Heather
Grey 3 / 1.

`es_proof.py --host URL` loads the round 4 corpus plus these records into a
run-named index, runs each query twice, writes `real_classes_proof.json` and
deletes the index. The baseline is BM25 over title (x2) and description
times a popularity boost (`log1p(sold_last_5_days)`, x1.5 for the top 15
bestsellers), with a search-time synonym `balloon => balloon, barrel`: it
mimics the live site. The policy column is the fix approximated in raw
Elasticsearch. A target is in bold. A test checks that the proof was taken
over the current records, that no target is in a baseline top 3 (class 15 instead claims that a bra is: an espresso cup is a cup and may lead too), that the
policy top 3 is all targets, and that this table is the proof's.

The pre-merge run collects `src/synthetic_ecommerce_data/domains/retail` (`testpaths`), and `tests/test_real_classes_proof_fresh_479.py`
holds the proof's fingerprint and its claim to the records the build makes now. A change to an
indexed field of the corpus is red there until `es_proof.py` is run and the proof committed (the
drawing is not indexed and does not count). `real_classes_proof.json` stays in git for now: it is
an Elasticsearch recording and CI has no Elasticsearch to rebuild it (gen#536 follow-up).

| # | Class | Query | Baseline top 5 (BM25 x popularity) | With the policy: top 5 | Policy (raw ES) |
|---|---|---|---|---|---|
| 2 | Sibling types share a head word | *mattress topper* | 1. Quilted Mattress Protector `PLT-MTPQLT`<br>2. Waterproof Mattress Protector `PLT-MTPWTP`<br>3. Deep Fill Mattress Topper Protector `PLT-MTPTOP`<br>4. Cool Touch Mattress Protector `PLT-MTPCOL`<br>5. Pocket Sprung Mattress `PLT-MTRPKT` | 1. **Memory Foam Mattress Topper `PLT-MTTMEM`**<br>2. **Hollowfibre Mattress Topper `PLT-MTTFIB`**<br>3. **Wool Mattress Topper `PLT-MTTWOL`**<br>4. Memory Foam 5cm Mattress Topper `BED-TOPMEM`<br>5. Quilted Mattress Protector `PLT-MTPQLT` | product_type = Mattress Topper x10; product_type = Mattress Protector or Mattress or Pillow Protector x0.2 |
| 3 | Over-broad style synonym plus a bestseller boost | *balloon jeans* | 1. Mid Rise Barrel Jeans `PLT-BRLMID`<br>2. High Rise Barrel Jeans `PLT-BRLHIG`<br>3. Girls' Barrel Jeans (6-16 Yrs) `PLT-BRLKID`<br>4. Barrel Leg Trousers `PLT-BRLTRS`<br>5. Straight Leg Jeans `PLT-STRJNS` | 1. **Balloon Leg Jeans `PLT-BLNLEG`**<br>2. **Cropped Balloon Jeans `PLT-BLNCRP`**<br>3. **High Waisted Balloon Jeans `PLT-BLNHIW`**<br>4. Mid Rise Barrel Jeans `PLT-BRLMID`<br>5. High Rise Barrel Jeans `PLT-BRLHIG` | leg_style = balloon x10 |
| 4 | A neckline word matched as a keyword | *womens boat neck top* | 1. Womens High Neck Ribbed Top `PLT-HNRIBT`<br>2. Womens Crew Neck Cotton Top `PLT-CNCOTT`<br>3. Womens Round Neck Jersey Top `PLT-RNJERS`<br>4. Womens Tie Neck Top and Trousers Set `PLT-NTSETS`<br>5. Womens Collared Jersey Top `PLT-COLTOP` | 1. **Striped Boat Neck Top `PLT-BNTSTR`**<br>2. **Boat Neck Jersey Top `PLT-BNTJER`**<br>3. **Slash Neck Long Sleeve Top `PLT-SNTLNG`**<br>4. Womens High Neck Ribbed Top `PLT-HNRIBT`<br>5. Womens Crew Neck Cotton Top `PLT-CNCOTT` | filter product_type = Top; neckline = boat or slash x10 |
| 5 | Product type, pattern and audience not enforced | *check contrast bomber jacket* | 1. Cord Bomber Jacket `PLT-BMBCRD`<br>2. Wool Blend Bomber Jacket `PLT-BMBWOL`<br>3. Check Suit Jacket `PLT-SUITCK`<br>4. Boys' Bomber Jacket (2-8 Yrs) `PLT-KIDBMB`<br>5. Baby Bomber Jacket (3-36 Mths) `PLT-BABBMB` | 1. **Check Bomber Jacket with Contrast Collar `PLT-CKBCON`**<br>2. **Wool Check Bomber Jacket `PLT-CKBWOL`**<br>3. **Padded Check Bomber `PLT-CKBPAD`**<br>4. Cord Bomber Jacket `PLT-BMBCRD`<br>5. Wool Blend Bomber Jacket `PLT-BMBWOL` | filter product_type = Bomber Jacket; filter audience = adult; pattern = check x5 |
| 6 | Size range and sale state not extracted | *petite sale* | 1. Tapered Trousers `PLT-TAPTRS`<br>2. Wide Leg Trousers `PLT-WIDTRS`<br>3. Straight Leg Jeans `PLT-STRJNS`<br>4. Slim Jeans `PLT-SLMJNS`<br>5. **Petite Straight Jeans `PLT-PETJNS`** | 1. **Petite Straight Jeans `PLT-PETJNS`**<br>2. **Petite Wrap Midi Dress `PLT-PETDRS`**<br>3. **Petite Wide Leg Trousers `PLT-PETTRS`** | filter size_range = petite; filter on sale (price < was_price) |
| 7 | Sale word ignored | *womens sale dresses* | 1. Womens Linen Midi Dress `PLT-FPLINN`<br>2. Womens Smocked Mini Dress `PLT-FPSMOK`<br>3. Womens Jersey T-Shirt Dress `PLT-FPTEES`<br>4. Womens Satin Slip Dress `PLT-FPSLIP`<br>5. Womens High Neck Ribbed Top `PLT-HNRIBT` | 1. **Womens Wrap Dress `PLT-SDWRAP`**<br>2. **Womens Tiered Maxi Dress `PLT-SDMAXI`**<br>3. **Womens Shirt Dress `PLT-SDSHRT`**<br>4. **Petite Wrap Midi Dress `PLT-PETDRS`** | filter product_type = Dress; filter audience = adult; filter on sale (price < was_price) |
| 9 | Pack count only in title spellings | *5 pack socks* | 1. Cotton Rich Socks 7 Pack `PLT-SK7PKC`<br>2. Kids' School Socks 5 Pack (6-16 Yrs) `PLT-SK5KID`<br>3. Striped Cotton Socks 3 Pack `PLT-SK3PKS`<br>4. **Bamboo Socks, Pack of 5 `PLT-SK5BMB`**<br>5. Cushioned Wool Walking Socks, Single Pair `PLT-SK1WAL` | 1. **Bamboo Socks, Pack of 5 `PLT-SK5BMB`**<br>2. **Sports Trainer Socks 5 Pack `PLT-SK5SPT`**<br>3. **Cotton Rich Ankle Socks 5pk `PLT-SK5PKC`** | filter units_per_pack = 5; filter audience = adult |
| 10 | A food word inside compounds and modifiers | *beer* | 1. Fiery Ginger Beer `PLT-GNGBER`<br>2. Cloudy Root Beer `PLT-RTBEER`<br>3. Beer Battered Haddock Fillets `PLT-BBHADD`<br>4. Malted Beer Bread `PLT-BRBRED`<br>5. Beer Battered Chunky Chips `PLT-BBCHIP` | 1. **Golden Table Beer `PLT-BRTABL`**<br>2. **4.8% Tropical Pineapple Sour Beer `PLT-BRTROP`**<br>3. **5.5% Hazy Wheat Beer `PLT-BRWHET`**<br>4. Fiery Ginger Beer `PLT-GNGBER`<br>5. Cloudy Root Beer `PLT-RTBEER` | route to Food & Drink/Beer, Wine & Spirits/Beer (recalled, boosted) |
| 11 | A fruit plural read as a flavour and a color | *oranges* | 1. Cranberry & Orange Panettone `PLT-PANCRO`<br>2. Chocolate & Orange Cookies `PLT-CKCORA`<br>3. Orange Hot Chocolate `PLT-HCORNG`<br>4. Orange Rose Bouquet `PLT-BQORNG`<br>5. Orange Graphic Tee `PLT-TEEW-ORANGE` | 1. **Blood Oranges `PLT-ORBLOD`**<br>2. **Navel Oranges `PLT-ORNAVL`**<br>3. **Seedless Easy Peelers `PLT-OREASY`**<br>4. **Valencia Oranges, Pack of 5 `PLT-ORANGS`**<br>5. Cranberry & Orange Panettone `PLT-PANCRO` | route to Food & Drink/Fruit & Vegetables/Fresh Fruit/Citrus Fruit/Oranges (recalled, boosted) |
| 12 | A type word that is also a color and a line name | *face cream* | 1. SPF 50 Face Sun Cream `PLT-SPFFCE`<br>2. Nourishing Face Oil `PLT-FCEOIL`<br>3. Loose Face Powder `PLT-PWDLSE`<br>4. Tinted Face Gel `PLT-TNTGEL`<br>5. Velvetmere Cream Body Oil Spray `PLT-VLCOIL` | 1. **Daily Hydrating Face Cream `PLT-FCDAYC`**<br>2. **Calming Face Cream `PLT-FCCALM`**<br>3. **Rich Night Cream `PLT-FCNGHT`**<br>4. SPF 50 Face Sun Cream `PLT-SPFFCE`<br>5. Nourishing Face Oil `PLT-FCEOIL` | route to Beauty/Skincare/Creams/Face Creams (recalled, boosted) |
| 13 | A size word not applied (mild) | *single bed* | 1. Single Cube Chairbed `PLT-CHRCUB`<br>2. Cushioned Wool Walking Socks, Single Pair `PLT-SK1WAL`<br>3. Ottoman Storage Bed `PLT-BDOTTO`<br>4. Upholstered Sleigh Bed `PLT-BDSLGH`<br>5. Panelled Wooden Bed `PLT-BDPANL` | 1. **Shaker Wooden Bed Frame `PLT-BDSHKR`**<br>2. **Metal Spindle Bed `PLT-BDMETL`**<br>3. **Upholstered Bed Frame `PLT-BDUPHL`**<br>4. Single Cube Chairbed `PLT-CHRCUB`<br>5. Memory Foam Mattress Topper `PLT-MTTMEM` | filter an in-stock SKU with bed_size = Single (3 ft); product_type = Bed x10 |
| 14 | A two-word color split into words | *rose gold* | 1. Blush Rose & Gold Eucalyptus Bouquet `PLT-BQBLSH`<br>2. White Rose Bouquet with Gold Foliage `PLT-BQWHGF`<br>3. Gold Plated Rose Quartz Hoop Earrings `PLT-RQHOOP`<br>4. Classic Red Rose Bouquet `PLT-BQREDR`<br>5. Orange Rose Bouquet `PLT-BQORNG` | 1. **Cubic Zirconia Stud Earrings `PLT-RGSTUD`**<br>2. **Slim Mesh Strap Watch `PLT-RGMESH`**<br>3. **Wireless Charging Pad `PLT-RGCHRG`**<br>4. **Glow Powder Highlighter `PLT-RGHLIT`**<br>5. **Touch Dimmable Table Lamp `PLT-RGLAMP`** | filter an in-stock SKU with color = Rose Gold |
| 15 | One word, a sense in two departments | *cups* | 1. Moulded Cup T-Shirt Bra `PLT-CUPMLD`<br>2. Lace Demi Cup Bra A-E `PLT-CUPDEM`<br>3. Smooth Full Cup Bra B-G `PLT-CUPFUL`<br>4. Car Cup Holder Organiser `PLT-CUPHLD`<br>5. Engraved Trophy Cup `PLT-CUPTRO` | 1. **Leakproof Reusable Travel Cup with Lid for Car Holders `PLT-DRKTRV`**<br>2. **Porcelain Espresso Cup Set in Gift Box `PLT-DRKSET`**<br>3. **Fine Bone China Tea Cup and Saucer for Afternoon Tea `PLT-DRKSAU`**<br>4. **Porcelain Mug `PLT-MUG10`**<br>5. **Ribbed Mug `PLT-MUG6`** | route to Home/Kitchen & Dining/Drinkware (recalled, boosted); off when the query says bra, demi, balcony or a cup size |
| 15 (control) | The other sense stays reachable: a bra | *d cup bra* | 1. **Moulded Cup T-Shirt Bra `PLT-CUPMLD`**<br>2. **Lace Demi Cup Bra A-E `PLT-CUPDEM`**<br>3. **Smooth Full Cup Bra B-G `PLT-CUPFUL`**<br>4. **Padded Balcony Bra `PLT-CUPBAL`**<br>5. **Seamless Smoothing Bra `PLT-OFRBRA`** | 1. **Moulded Cup T-Shirt Bra `PLT-CUPMLD`**<br>2. **Lace Demi Cup Bra A-E `PLT-CUPDEM`**<br>3. **Smooth Full Cup Bra B-G `PLT-CUPFUL`**<br>4. **Padded Balcony Bra `PLT-CUPBAL`**<br>5. **Seamless Smoothing Bra `PLT-OFRBRA`** | the same policy, off for this query |

Class 15 is a word with a sense in two departments: a bare *cups* is
drinkware in Home, and the cup of a bra (or a cup size) in Lingerie. Bras
titled "... Cup Bra" outsell the drinkware, and most drinkware says "Mug" or
"Tumbler", so without a policy the bras win. The policy routes a bare cup(s)
to the Drinkware node (recalling a mug that never says cup) and is off when
the query holds a bra word (`class_rows.BRA_WORDS`: bra, demi, balcony, a cup
size such as "D cup", "34DD" or "A-E"). Its control row, *d cup bra*, runs
with the same policy on and must still return bras: `ClassRow.controls` holds
such queries, and the proof records them under `controls`. The collision is
also a row of `class_rows.COLLISIONS`, with both meanings and the shopper
each one belongs to.

The cross-cutting patterns show in the table: the barrel bestseller leads
the balloon baseline (one tile however many colors it has: no collapse is
needed when a style is one document); kids and baby bombers enter an adult query;
and popularity lifts every distractor above a better text match. Class 9 is
an on-stage demo case: the pack count is a style attribute
(`units_per_pack`, a numeric count in `C62`, as industrial states a package
quantity) and the titles spell it "5 Pack", "5pk" and "Pack of 5", so the
"5pk" pack never matches the text. Class 8 (food words) is not planted: the
live site now redirects it.

### The output standard, and the retail export

Every domain's nested documents meet one output standard (gen#125):
`src/synthetic_ecommerce_data/core/standard.py` names its fields (exactly the
ones `emit.NESTED_MAPPING` declares) and `check_catalog()` validates a catalog
against it; `tests/test_output_standard.py` runs it over a fresh industrial
build, `golden-catalog/nested.jsonl` and the retail export, and over planted
defects. One attribute key has one class: `check_catalog(..., one_class_per_key=True)`
(on for retail, in `scale.py` and the test) refuses a key that carries a `unit_code` on
some entries and none on others, which the Engine refuses to start on. A measured value
(`5 ft`, which the core reads as a length) goes under its own key (a tree's `item_height`),
never under `size`. One concept has one key (gen#227): a measured height is `item_height`
(beside `item_width`, `item_depth` and `item_length`) on a sofa, a lamp, a doll, an olive tree and a
Christmas tree alike, and a furniture piece's storage is `storage_feature` (`Lift-Top`, `Shelf`,
`Drawer`, or `None` for no storage). `src/synthetic_ecommerce_data/domains/retail/key_guard.py` names each concept, its
winning key and the keys that are another concept by design (`heel_height`, a grocery's `storage`),
and `tests/test_retail_attribute_keys_227.py` refuses a second key for a concept. The metric,
`key_guard.keys_per_concept`, is 1 for every concept. A new concept that two types could name
differently is added to `CONCEPTS`, with its winner and why. The text agreement check (`text_contradictions`, on by default) runs
on industrial too (gen#139). It reads a title or description as contradicting a value only when
the text names another value of the key's leaf pool and none of the document's own, and it
leaves out: a pool value whose words sit inside one of the document's own values ("Steel" on
18-8 Stainless Steel), a comparison or an equivalence to the end of its sentence ("Higher
strength than Grade 5.", "Equivalent to DIN 912 / ISO 4762.") and a parenthesised tolerance
class ("(ISO 492 Normal class)"). Industrial's hammer text-match decoys (gen#294) name a handle
or kind their attributes do not hold, by design: `hammers.decoy_ids(docs)` is their
`text_exempt`, by id, never a looser rule. A variant's `price` is in its `currency` (ISO 4217), never converted:
industrial writes `USD`, retail
writes `GBP`; neither writes a `price_usd`. Availability is the `in_stock` yes/no; `stock`, the count, is
written only by a domain that models one (industrial). Industrial also writes two
plain fields on every SKU (gen#14), `pricing_unit` (`Each`, or `Per Pack` when the SKU
publishes a `Units per Pack` above 1) and `order_multiple` (a whole number, 1 today):
they are fields beside `price`, never variants or facets. A field marked optional
(`series`, `ingredients`, `description`, `stock`, `pricing_unit`,
`order_multiple`) is absent, never null,
on a document that has none; the grocery's food-only `ingredients` is one. A domain
may keep an entry out of the flat `text` while it stays a facet
(`standard.flat_documents(..., text_skip=...)`; the grocery's allergen warnings and
dietary claims).

`src/synthetic_ecommerce_data/domains/retail/export.py` turns the 361-style build into that
standard: `skus` become `variants`, each SKU option a variant-level attribute
entry (a measurement split into `value`, `unit_code` and `value_canonical`);
color and size options, the `promotion` and other flags, rating and the other
retail-only fields become product-level entries (no `department`: see below); `image_id` is
`<product type>/<product id>/<sku id>`, one file per SKU, and `drawing_id` is the drawing
spec digest that file draws, served under `/images/retail` from the image release
([The image release: one set, one file per SKU](images.md#the-image-release-one-set-one-file-per-sku)). Every record states
its own `product_type` and `category_leaf` (the jeans, bra, bedding, beauty
and planted single-SKU records gained theirs in the record builders). A
percent (ABV, discount) is a plain number with `(%)` in its name: prism
spells no percent unit, so `P1` is not a unit code here and the validator
refuses it.

**`promotion`, label "Sale" (gen#189).** It replaced the boolean `offer`
("Offer: yes / no"). It is a multi-valued keyword, so a new campaign is a new
value and needs no remapping. Every product with a `was_price` carries "On sale";
a product in the seeded campaign (one reduced product in three, "Christmas
promotion") also carries the campaign's name, which never replaces "On sale".
A product with no `was_price` has no `promotion` entry at all, so the facet
never shows a "Not on sale" row. `was_price` and `discount_pct` stay. Multi-buy
is out of scope and becomes its own field later. The values and the rule are in
`src/synthetic_ecommerce_data/domains/retail/promotion.py`; `tests/test_retail_promotion_189.py`
checks every layer. A loader that read `offer` (a facet config, a field map)
reads `promotion` instead; the catalog is reloaded once with #186 to #189.

**A share of every people department is reduced (gen#359).** Only Womens
products were reduced, so "mens sale shirts" and "kids sale shoes" found nothing
once `sale` became the exact filter `promotion` = "On sale". Now a share of each
department's SKUs has a `was_price`, with `discount_pct` and `promotion`: Womens
and Mens 8%, Kids 10% and Baby 25% (Baby has about 1,400 SKUs, and the ask is a
few hundred reduced SKUs across at least three product types in each of the
four). The shares and the rule are in `src/synthetic_ecommerce_data/domains/retail/sale_share.py`,
chosen by a hash of the style id and not by the build's random generator, so no
other style moves. A petite style, a planted decoy and a failure-class row are
never reduced, which keeps "petite sale" a pair only a policy may honour.
`tests/test_retail_sale_share_359.py` checks the counts and that a reduced
document is marked the same way whoever made it. The was-price is taken off the
dearest SKU, so every size of a reduced style is under it (`price < was_price`);
`discount_pct` states the cheapest SKU's discount.

The retail build also writes industrial's **flat** shape, one document per
SKU, which is what elastic/prism-industrial-products loads (as its
`catalog.ndjson`, from `golden-catalog/flat.jsonl`); no loader reads the
nested shape yet. `standard.flat_documents()` projects a nested document to
it: the SKU's own attributes replace the product's under the same key, and
`facets_num` holds every measured value and the facts the domain names as
numbers (retail's rating, bestseller rank, was price, ABV and discount), so
those can be range-filtered. The keys and types are industrial's except that
industrial also has `stock`, `pricing_unit`, `order_multiple`, `mfr_part_number`,
`dimension_provenance` and `spec_quality`, which retail has not
(`tests/test_output_standard.py` pins that list). To write both files:

    uv run python -m synthetic_ecommerce_data.domains.retail.export OUTDIR   # nested.jsonl, flat.jsonl

**The Combined loader takes every SKU of it.** The loader projects the flat export before it
writes (`combined_catalog.py` in elastic/prism-industrial-products) and refuses a SKU whose
`size` is in no size system, or whose bare `length` or `width` would be renamed onto a
`garment_length` or `fit_width` the SKU already writes (gen#279: a handbag's `Mini`, and a
skirt's Petite/Regular/Long axis, now `fit_length`). `tests/test_retail_combined_loader_279.py`
runs both checks over every authored SKU. A new size shape or a new rename in the projection is a
row added to its mirror there; a key a SKU axis shares with a style attribute is named apart.

### The merchandising score

Every product, Retail and Industrial, carries `merchandising_score`: an integer 0 to 100, the
retailer's own blended ranking preference (gen#182). The nested product has it top-level
(optional in the standard, range-checked by `check_catalog`); every flat document has it as
`facets_num.merchandising_score`, so a field map can point at it. It is a ranking signal, not a
shopper facet: it is in no `facets`, `attributes` or `text`.

`src/synthetic_ecommerce_data/core/merchandising.py` derives it from a SHA-256 of the
product's id and the product's own signal, so it draws nothing from the generator's stream (no
other value of a build moved), the same seed gives the same scores, and a product scores the
same in a one-type build, any subset and the whole catalog (gen#183). Half the score follows the product's signal
and half is an independent draw, so boosting on it reorders a page that popularity alone
ranked. Of the products whose signal is weak, one in five is a "strategic push" scoring 80 or
more: a few percent of the catalog, high score on weak popularity. Retail's signal blends
`sold_last_5_days`, `rating` and `discount` (`export.merchandising`); a style with none of
them (round 4's) takes the independent draw alone and is never a push. Industrial models
neither margin nor popularity, so a line's signal is its SKUs' mean `stock`, and every SKU of
a line shares the line's score. `tests/test_merchandising_score_182.py` pins determinism, the
range, full coverage, a rank-correlation band against popularity and the push share.

### Variant axes

Every product, Retail and Industrial, states `variant_axes` (gen#47): the ordered list of the
attribute keys a shopper selects on the product page, coarsest first (`["color", "size_uk"]`,
`["length"]`), `[]` for a single SKU. It is top-level on the nested product and on every flat
document, the same on every SKU of a `product_id`, and each key is the one the flat document
stores the attribute under (`facets`), so a consumer looks up each hit's values by key. It
carries no display names: a consumer's field map names each key.

`core/variant_axes.py` derives it from the SKUs the generator emitted: the attributes that vary
across the product, less the *derived* ones (a nut's width across flats follows its thread size,
a UK size follows the US size), in the generator's own order. What remains names exactly one
SKU. `tests/test_variant_axes_47.py` pins the issue's five invariants on both builds, each with a
planted failure. Not every combination exists, so a consumer limits a dropdown to the
combinations the product's SKUs offer.

### The retail domain at a size: `scale.py --skus N`

**The audience facet and the spelling of a facet**. The tree keeps its Womens, Mens
and Kids roots, and every SKU of a worn department (Clothing, Footwear, Lingerie & Nightwear),
or under a Womens, Mens or Kids root, also carries exactly one `audience`: `Womens`, `Mens`,
`Girls`, `Boys`, `Baby` or `Unisex` (`audience.py`; a template's own value wins, `Kids/Girls`
is Girls, `Kids/Boys` is Boys, `Kids/Baby` is Baby, the rest of Kids is Unisex). A product type has one name:
"Tee" is written "T-Shirt" (`export.PRODUCT_TYPE_FOLDS`; the image ids keep the authored type,
so none is re-rendered); `export.VALUE_CASE` writes `pattern` lower case and `rise` as `High`, `Mid` or `Low`.
`tests/test_retail_audience.py` refuses a facet with two values that differ only in case.
The roots are `Mens`, `Womens` and `Kids`, spelled as shoppers say them (gen#304; they were `Men` and
`Women`): the department, read from the top level, moves with them, and
`tests/test_retail_mens_womens_roots_304.py` fails if a whole node `Men` or `Women` returns at any layer.
The generator derives no spelling variants of a node (mens, men's, men): the catalogue repo's
vocabularies own those.
"Cleaning & Janitorial" is a department, not a root: its kitchen cleaners sit under `Cleaning`.

**There is no top-level `Accessories` root** (gen#248). Every accessory leaf sits under a
department as `<Department> > Accessories > <leaf>`: `Mens > Accessories > Belts`,
`Beauty > Accessories > Wash Bags`, and the bags, purses and umbrellas under `Womens > Accessories`
(`Bags > Handbags`, `Bags > Backpacks`, `Bags > Tote Bags`, `Purses & Wallets > Purses`,
`Umbrellas`). A root would show as a separate department in the store's department filter. The
unisex goods (backpack, tote, umbrella) stay one product in one place, under the department whose
shoppers the generator targets for bags; the `audience` facet says `Unisex`, the path does not.
`tests/test_retail_accessories_under_departments_248.py` guards it.

**Worn accessories (gen#422)**: the issue lists belts, hats and caps, scarves, gloves, sunglasses
and wallets under `Accessories > ...`; with no root they sit under `Womens > Accessories` (a belt
or a wallet for men under `Mens > Accessories`), each a spec under `type_specs/` with its own
drawing shape registered in the spec module. Done: sunglasses (`type_specs/sunglasses.py`: five
frames, three lenses, UV400, the six main colors; its decoys are a UV400 name on a pair with no
UV protection, a blue tint in the text of a black frame, a color word and a category noun in a range name
and another brand's name in the text).
Belts (`type_specs/belt.py`, shape `belt_buckled`: four materials, three buckles, the waist in
inches as a measured SKU axis), hats and caps (`type_specs/hat_cap.py`: five kinds in one size,
S/M and L/XL) and gloves (`type_specs/gloves.py`: four kinds, a lining, S to XL, whose SKU axis is `glove_size_letter`: the baseball glove's `glove_size` is in inches) follow
the same way, each with the six main colors, two brands and decoys of classes 4, 5, 6 (two: a color
word and another category's noun in a range name) and 7. Every spec decoy is exempt from the output
standard's text check (`scale.TEXT_EXEMPT`), as the other text-match decoys are. Belt left the
legacy type list (deleted since, gen#537). Scarves (`type_specs/scarf.py`, shape `scarf`: four kinds, a material and a measured length, `Womens > Accessories > Scarves`) and wallets (`type_specs/wallet.py`, shape `wallet_fold`: four kinds, a material and RFID blocking, `Mens > Accessories > Wallets`) finish the six, in the same way with color as the only SKU axis. `feature_decoys/accessories_422.py` holds the class 8 decoys: a belt sander, a screw cap, a pen cap and two scarf stores. `tests/test_retail_accessories_queries_422.py` holds every query shape of the issue on the ceiling build, and the six types' growth of at least 150 SKUs.

**The store's department is the top level of `category_path`, and no document states one**
(gen#281). The retail tree has exactly thirteen roots, `core/departments.RETAIL`: Womens, Mens,
Kids, Food & drink, Home, Beauty, Cleaning, Toys, Gifts, Garden, Sports & outdoors (gen#265),
Electronics and Health (gen#968, [retail-health.md](retail-health.md)). That closed list is core's, beside industrial's three, and the output standard
refuses a top level off it (slice 3 of the 2026-10-28 ruling on #125; README, "Every path starts
at its department"). Food sits under Food &
Drink, Baby under Kids (`Kids > Baby > ...`) and Electricals under Home (`Home > Electricals >
...`), each with its subtree intact; a product still sits in one place, unless it is filed at several
(next paragraph). The documents carry no
`department` attribute or flat column (its values mixed audience, Clothing, with product kind,
Footwear): the one fact it held that no other attribute does, the safety boot's Workwear & PPE,
is carried by its `safety_rating` and `toe_cap`. A consumer reads the department from
`category_path[0]`. The build records keep a `department` of their own (`departments.py`'s
closed list), an internal classification the ceiling build's brand pools, floors and share
read; `export.DROPPED` keeps it out of every document.

**A product at several category paths: the mugs** (gen#602). Some mugs are kitchen drinkware,
some are gifts and some are both (gen#1522, [retail-prototype/gift-mugs-1522.md](retail-prototype/gift-mugs-1522.md)):
a gift mug sits at `Gifts > Mugs` only, an everyday mug at `Home > Kitchen & dining > Drinkware > Mugs`
only, and an everyday mug that is a good gift too is filed at both. A mug at both stays one document (one `product_id`, one listing; the
`duplicate_record` distractor is the only duplicate) and carries `category_paths`: its primary
`category_path` first, then each further path, so such a mug reads
`"category_paths": [["Gifts", "Mugs"], ["Home", "Kitchen & dining", "Drinkware", "Mugs"]]`.
`category_path`, `category_leaf` and `category_depth` keep describing the primary path; a product
with one path has no `category_paths`. This is the worked example for any later product filed twice
(`multi_path.py` names each pair and the decoys it leaves alone). The rules: the standard
(`core/standard.py`) takes `category_paths` as a non-empty list of node-name lists with the primary
first and no path twice, and `real_classes.check_category_paths` holds every path to the tree rules
(three levels, clean names, no bucket, no leaf that is also a parent, one depth per node name). The
prism projection (`prism/index.py`) makes `category_path_joined` the union of the cumulative paths,
each once, so both category facets count a mug once and a filter on either path finds all of them.
The flat `text` holds the primary path and then the nodes each further path adds, each once
(`standard.flat_documents`, gen#606), so a search reaches a mug at either path as well.
The decoy mugs of `decor_rows.py` (an ornament, a thank-you card) keep their one Home path; other
drinkware (travel cups, tumblers, cups and saucers, espresso sets) is not yet filed twice;
`tests/test_retail_mug_paths_602.py` pins it. The eyewear already in the catalogue, industrial
protective glasses among it, is filed under `Eyewear` too, and a racket sports pair rated for
work as well sits at both protective places:
[eyewear-1520.md](retail-prototype/eyewear-1520.md). A leather gardening glove is filed at
`Garden > Garden tools > Gardening gloves` and at `Workshop & safety > Safety > Hand protection > Work gloves`
([gloves-sections-1521](retail-prototype/gloves-sections-1521.md)); two kinds of industrial glove are
filed in a retail section too ([work-gloves-1521](industrial-types/work-gloves-1521.md)). The retail loader in
`elastic/prism-retail-and-industrial` builds `category_path_joined` as the same union
(elastic/prism-retail-and-industrial-old#772).

The court shoes are the second pair (gen#606): a retailer keeps Heels as its own group and treats
dress as an occasion across types, so every court shoe, the decoys too, has the primary
`Womens > Shoes > Heels > Court shoes` and also `Womens > Shoes > Formal shoes > Court shoes`. The
second path ends in `Court shoes` because a leaf is never a parent; a filter on
`Womens/Shoes/Formal shoes` finds them through the union, and `Formal shoes` in their `text` lets
the query "formal shoes" match them. `tests/test_retail_formal_shoes_606.py` pins it.

The safety boots sit under an industrial department too (gen#1519), as leather gardening gloves do (gen#1521): a retailer
lists them in its boots section and a trade supplier in its safety section, so every men's and
women's safety boot, the decoys too, keeps its primary `<Root> > Shoes > Boots > Safety boots` and
is also filed at `Workshop & safety > Safety > Foot protection > Safety boots`, beside the
industrial `Eye protection` and `Hand protection`. The women's range and what the search shows are
in [retail-prototype/safety-boots-two-sections-1519.md](retail-prototype/safety-boots-two-sections-1519.md);
`tests/test_retail_safety_boot_paths_1519.py` pins it.

**A type sits under its generic category** (gen#283). `Sofas` holds `Corner Sofas`, `Recliner Sofas`,
`Modular Sofas`, `Chaise Sofas` and `Sofa Beds`, so a filter on `Home/Furniture/Sofas` takes every sofa
and "corner sofa" can still narrow to its own child. The same holds for `Tables` (coffee, dining, side),
`Lighting > Lamps` and `Lighting > Lights`, `Fans`, `Drills`, `Tool Sets`, `Skincare > Creams`,
`Kitchen & Surfaces > Cleaners`, `Milk > Plant Milk`, `Biscuits & Snacks > Crisps`, `Bedding > Kids' Bedding`
and `Beer, Wine & Spirits > Beer`. `src/synthetic_ecommerce_data/domains/retail/tree_guard.py` states four rules and
`tests/test_retail_tree_nesting_283.py` runs them over the shipped documents, not the build
records: (a) no node has a sibling whose label is a word-suffix of another's (`Sofas` beside `Corner Sofas`,
`Skinny Jeans` beside `Super Skinny Jeans`); (b) three or more siblings that share a head noun sit under a parent that names it, or are listed in the guard's `EXCEPTIONS` with a reason; (c) a product whose
title names a more specific node of its own department sits in that node; (d) a label is read right without its breadcrumb ([gen#299](retail-prototype/juice-children-299.md)). Two siblings (`Bath Towels`,
`Beach Towels`) need no parent. A product still sits in exactly one place.
`tests/test_retail_departments_281.py` holds the root list at every layer, and
`retail_figures.figures()` records the ceiling's styles and SKUs per top level
(`ceiling.top_levels`).

**A fit or a bra style is a filter, not a leaf**. A jean sits at `<Root>/Jeans` and a pair of
trousers at `<Root>/Trousers`, its fit in `leg_fit` alone (the failure-class rows' `leg_style`
is folded into it). A bra sits at `Womens/Lingerie/Bras`, unless it is a Sports, Nursing, Sleep,
Post-Surgery or Mastectomy bra, whose node stays; its old style leaf is split into `bra_shape`,
`padding`, `back_style` and `fabric` (`facet_leaves.BRA_LEAVES`). `fabric` is the fibre or weave a
shopper names (Cotton, Linen, Denim, Oxford, Silk, Nylon), from one closed list. A grade or blend
("98% Cotton, 2% Elastane") leaves its fibre as the fabric and becomes the document's
`fibre_content`, a detail in no facet (`facet_leaves.FABRIC_MOVES`, gen#187; no `composition`). A blend names fibres:
"Cotton Blend" leaves Cotton as the fabric and "Cotton Jersey" leaves Jersey (gen#258); the tailored shorts' "Polyester Blend" is Suiting by their text, a move keyed by (product type, value) in `facet_leaves.TYPED_FABRIC_MOVES` (gen#291). A fabric has one name (Faux Leather, not also Leather-Look or Leather Look), and a use, a pocket style or a fit is never a
fabric: sports leggings are Knitted with a Compression `leg_fit`, cargo joggers are Twill with
cargo pockets, and cycling shorts carry the Compression `leg_fit` and no fabric. The list also holds the fibres a
shopper types before a garment (Leather, Suede, Faux Suede, Wool, Cashmere, Crochet, Muslin, Voile,
Brushed Cotton; gen#187's coverage review): skirts carry the first seven. Any other garment with no
`fabric` of its own also carries the fibres its `material` names (`facet_leaves.MATERIAL_FABRICS`, exact rows,
the `material` kept: a Dress "Linen blend" is Linen, a Polo Shirt "Cotton" is Cotton, a coat "Wool Cashmere
blend" is Wool and Cashmere) and its title names (`facet_leaves.stated_fabrics`: "Cotton Crew Neck Tee",
"Wool Check Bomber Jacket", "Boat Neck Jersey Top"). A fibre followed by a hyphen is no claim ("Leather-Look",
"Cashmere-Feel", "Wool-Free", "Fleece-Lined"): those titles are the text-match decoys. A brushed cotton
flannel is Flannel and Brushed Cotton (`facet_leaves.FABRIC_ALSO`). Viscose joined the list. A new garment
`material` that names a listed fibre is a row in the table or a reason in `MATERIAL_NOT_FABRIC`, and the
tests fail until it is. Only a garment gets this: a bag, a belt, a watch, jewellery, a shoe and homeware
(`facet_leaves.NON_TEXTILE_TYPES`, and every department but Clothing and Lingerie & Nightwear) keep their own
`material` or `upper_material` ("leather", "suede", Leather, Faux Leather), so one concept has one facet and
the fabric marker reads `fabric` alone; a retailer who wants "leather boots" or "leather sofa" to match adds
`upper_material` and `material` as marker sources on the catalogue side. Homeware keeps its own `material`
facet (Seagrass, Bone China, Melamine, Stainless Steel, Cast Iron). A skirt that only names a fibre in a
trim, a lining or a belt is a text-match decoy for it (gen#294). Only the document changes (`export.standard_document`):
the build record keeps its leaf, so the derivation and every image id are what they were, and a
title keeps its words ("Skinny Jeans"). `tests/test_retail_facet_leaves.py` refuses a node
under Jeans, Trousers or Bras that names one of those values, a `fabric` holding a percentage,
a comma-joined fibre list or a fibre alone, a jean without a `leg_fit` or a
bra without a `bra_shape`, and a facet with two values that differ only in case or hyphenation.

`src/synthetic_ecommerce_data/domains/retail/scale.py --skus 20000 --out retail.jsonl` builds the
retail domain to a target SKU count, writes it in the standard, and prints a
report:
- the coverage (styles, SKUs per department, products per leaf, attribute fill
  per type, image ids and distinct drawings);
- the distinctness (duplicate titles, clones, and same-leaf near-duplicate
  listings on a sample);
- the picture sharing: the share of products whose hero picture another product of
  their leaf draws too, whatever the price and title (catalog-wide and per leaf,
  gen#1023), and the distinct prices per leaf (min and median);
- the `check_catalog` problem count, the build time and the peak memory.

The templates (`templates` in `retail_figures.figures()`) come first: the authored
styles, then the deep-SKU jeans,
bras and shoes that only the scaled catalog carries (`scale_rows.py`), then the toys,
garden, gifts, cleaning, food, beauty and home styles that hold every department at
at least its floor of styles (`breadth_rows.py`, below), then one or two plain products in each of a first increment of new leaves (`BREADTH_34`, gen#34: cutlery sets, dinner sets, claw hammers, perfume, seeds, oven cleaners (cherries moved to the grocery `CHY` family, gen#445); every set carries a `piece_count` (a C62 count, agreeing with its title and rising with its price) and every cordless drill a `voltage_v` (unit code VLT), gen#173 (the drills themselves are type specs now, gen#191: see [retail-drills-191.md](retail-drills-191.md)); more leaves are further rows there, and `tests/test_retail_breadth_34.py` holds that each is a leaf no other template uses), then the furniture (`furniture_rows.py`, gen#199: dining tables by seat count, top outline and top material (a glass top draws translucent, a marble-effect top veined, gen#226) with their sizes in `item_width` and `item_length`, dining chairs sold single or as a set with `units_per_pack`, coffee and side tables, bookcases with their height in `item_height`, wardrobes, chests of drawers and mirrors, each drawn by its own shape in `kit_furniture.py`; no derived style copies one, and `tests/test_retail_furniture_199.py` holds the range and `tests/test_retail_furniture_drawings_226.py` that a White piece draws white), then the styles that
three failure classes need (`distractor_rows.py`; `baseline_rank.py` ranks a build
without a policy, and `tests/test_retail_distractors.py` holds the result): mattress
protectors, mattresses and pillow protectors that out-sell the toppers; bestselling
barrel-leg jeans whose text says balloon; 150 petite styles with a minority on sale,
and 60 sale styles that never say petite, and the steak class (gen#264: seven steak-knife styles, a steak plate, board and cast-iron weight that lead `steak`, each with a material and none derived (gen#268), with the beef steaks and tinned tuna steaks the grocery build adds as families `SKS` to `SKW` and `TUS`), then the shirts (`shirt_rows.py`: Oxford,
Flannel, Linen and Denim, for Mens and Womens, under `Tops/Shirts`, typed `Shirt`;
no derived style copies one), then the living-room seating (`sofa_rows.py`, gen#196:
sofas sold as 2, 2.5, 3 and 4 seaters, left- and right-hand corner and chaise sofas,
modular, recliner and sofa-bed sofas, armchairs and footstools, each drawn by its own
shape in `kit_seating.py`; a sofa, corner sofa and chaise sofa is drawn with exactly the whole seat
cushions its `seat_count` states (a corner sofa's return and corner seats are counted in it), a U-shaped
corner sofa is drawn as a U by its own `u_sofa` shape, a back along the run and along each return, the space
between the returns open and the run at least one seat wide (#1105, `tests/test_retail_u_sofa_1105.py`), a chaise has its
back along the whole rear, and a sofa bed's and a topper's `depth` is a bare number in `CMT` with a millimeter
canonical value (gen#225, `tests/test_retail_seating_225.py`); no derived style copies one, and
`tests/test_retail_seating_196.py` holds the range), then the household styles (`household_rows.py`, gen#200:
saucepans, frying pans, casserole dishes, kitchen bins, storage boxes, laundry baskets,
clothes airers and mops, each drawn by `kit_household.py` with the count its record states
(pans in a set, bin lids, basket compartments, airer tiers); no derived style copies one,
and `tests/test_retail_household_200.py` holds them; Silver Chef's stainless steel and silver-plated
cookware, utensils and cutlery sit there too, a brand that shares a word with a material (#1380):
[retail-prototype/silver-chef-1380.md](retail-prototype/silver-chef-1380.md)), then the lower-body styles (`lowerbody_rows.py`,
gen#206: leggings, joggers, shorts, cycling shorts, tracksuits and skirts, each drawn by `kit_lowerbody.py`
with the marks its record states (pockets, cargo pockets, belt loops, pieces, tiers, a pad); no derived
style copies one, and `tests/test_retail_lowerbody_206.py` holds them), then the small appliances (`appliance_rows.py`, gen#202:
desk, pedestal, tower, ceiling and handheld fans, heaters, kettles
and toasters, each drawn by `kit_appliances.py`; none is derived from), then the underwear and nightwear (`underwear_rows.py`, gen#208: knickers,
tights, vests, slips, shapewear, dressing gowns and boxers with a pack axis,
drawn by `kit_underwear.py`; none is derived), then the swimwear (nine specs under `type_specs/`, rows in `swimwear_rows.py`, gen#212: swimsuits (cut, tummy control, padded cups, leg cut, a cup axis), bikini tops and bottoms sold as separates (top shape, rise, tie side), tankinis, swim shorts, kids' and baby swimsuits (UPF, sleeve, nappy friendly), swim bottoms (cut; period swimwear until gen#780), cover-ups and kaftans and changing robes under the `Swimwear` node of Womens, Mens and Kids, each its own shape in `kit_swimwear.py` with the marks its record states, the six main colors and apparel text-match decoys; copied by no derived style, `tests/test_retail_swimwear_212.py`), then the toys (`toys_rows.py`, gen#201: building sets, jigsaws, board games, dolls, wooden toys, role play toys, arts and crafts kits and ride-ons, drawn by `kit_toys.py`; every style carries an `age_range` and most a `toy_type`, a jigsaw's finished size is its `item_length` and `item_width` in `CMT` (canonical value in millimeters) beside the `finished_size` text (gen#261), four invented character ranges (`line`) each span several kinds, and a counted mark in the drawing equals the count the record states, `tests/test_retail_toys_201.py`; a toy vehicle or ride-on whose paint is a free choice is sold in ten colors, one SKU and drawing each, a bike or trike in wheel sizes (the `wheel_size` axis, drawn to scale), and a style whose color is its identity (a police car, a taxi, a fire engine, bare wood) keeps one and says why in its `fixed_color`, `tests/test_retail_toy_vehicle_colors_271.py`; no derived style copies one; kites, play kitchens, dolls' houses, card games, marble runs and water guns have their own specs and drawings, [retail-toys-depth.md](retail-toys-depth.md), gen#424; babywear and nursery types, sleepsuits to nursery storage, have their own specs and shapes too, [retail-babywear.md](retail-babywear.md), gen#213), then the lighting (`lighting_rows.py`, gen#197: floor,
table, desk, ceiling and wall lights and lampshades under `Home/Lighting` (`Lamps`, `Lights`), each typed by
its name; a SKU is a color times a finish, a shade color or a diameter, and its image draws
that SKU's own value; a light's color temperature is a kelvin count with unit code `KEL` under the one key `color_temperature`, never `3000K` in the value, gen#232; a tunable desk lamp holds its two ends as two entries under that same key, 2700 and 6500, and no minimum or maximum key exists, gen#498; only a light whose source comes with it states one, a bulb or a lamp with an `Integrated LED` fitting, and a fitting that takes a replaceable bulb (E27, E14, GU10, B22) states none; `Home/Lighting/Light Bulbs` (`type_specs/light_bulb.py`, gen#498) holds 32 LED bulbs, a GLS, candle or spotlight in each of the four fittings, two wattages each, a listing for each of 2700K Warm White, 3000K Soft White, 4000K Cool White and 6500K Daylight, with the box name and the kelvin in the title, drawn by `kit_lighting.light_bulb` in the glow of its temperature, and 12 text-match decoys (paints, scented candles, towels, face cloths, a cushion, a shirt and skin creams), `tests/test_retail_light_bulbs_498.py`), then the bags, umbrellas and jewelry (`accessory_rows.py`,
gen#207; likewise copied by no derived style), then the Sports & Outdoors styles (`sports_rows.py`, gen#265 and gen#368: camping, yoga & fitness, cycling pumps, baseball, swimming, team and racket sports, drawn by `kit_sports.py`, copied by no derived style; leaves, filters and types not built in [docs/retail-sports-tree.md](retail-sports-tree.md), `tests/test_retail_sports_265.py`), then the school uniform styles (`school_rows.py`, gen#205, first increment: school trousers, skirts, pinafores and shirts under `Kids/School Uniform`; drawn by `kit_school.py`, school-age sizes `3-4 Yrs` to `15-16 Yrs`, fit, adjustable waist, style, sleeve and pack as structured attributes, decoys from `decoy_apparel.py`, copied by no derived style, `tests/test_retail_school_205.py`), then the garden machines (`garden_rows.py`, gen#203, first increment: lawn mowers, robot mowers, grass trimmers and barbecues under `Garden`, drawn by `kit_garden.py`, with text-match decoys, [docs/retail-garden.md](retail-garden.md); copied by no derived style), then the garden hoses (`type_specs/garden_hose.py`, gen#292: a reinforced and an expandable hose under `Garden/Watering/Garden Hoses`, drawn by `kit_garden.py`, a SKU axis in metres (`item_length`) and the six main colors, with 15 text-match decoys in `garden_rows.py`, copied by no derived style, `tests/test_retail_garden_292.py`), then the gifts (`gifts_rows.py` and `type_specs/gift_mug.py`, `greeting_card.py`, `notebook.py`, `money_box.py`, `gift_hamper.py`, gen#425: 26 styles (SKU count 180) of mugs, greeting cards, notebooks, money boxes and pamper hampers under `Gifts`, each drawn by its own shape in `kit_gifts.py`, the six main colors, ten text-match decoys in `decoy_product_words.py` ([docs/retail-product-word-decoys.md](retail-product-word-decoys.md)), copied by no derived style, `tests/test_retail_gifts_425.py`), then the home accessories and decor (`type_specs/clock.py`, `ornament.py`, `artificial_flowers.py`, `decorative_tray.py`, `door_stop.py`, `wallpaper.py`, `diary.py` and `picnic_blanket.py`, gen#217: clocks (wall, mantel and alarm), ornaments, artificial flowers and stems (loose or in a vase), decorative and trinket trays, door stops, wallpaper, diaries and picnic blankets under `Home`, `Gifts` and `Sports & Outdoors`, each drawn by its own shape in `kit_decor.py` (the picnic blanket in `kit_sports.py`, with the Sports & Outdoors types, its two decoys in `decoy_product_words.py`) with the variant axis as a drawing param, a SKU axis in centimetres or metres (`export.OPTIONS` gains `roll_length_m`) and the six main colors, with 18 text-match decoys of other departments in `decor_rows.py` and a digital watch that names an alarm clock in `type_specs/digital_watch.py`; greeting cards are gen#425's; copied by no derived style, `tests/test_retail_decor_217.py`), then jewellery and watches (`type_specs/hoop_earrings.py`, `drop_earrings.py`, `analog_watch.py`, `digital_watch.py`, `fitness_band.py`, gen#423: five new types beside the legacy `Earrings` and `Watch`, drawn by `kit_jewellery.py`; earrings vary by metal, a watch or band by strap color times a case diameter in millimetres (`case_diameter`), with a strap, water resistance in metres and an audience as attributes, and two text-match decoys per type; copied by no derived style, `tests/test_retail_jewellery_watches_423.py`), then the near-white apparel and main-color bras (`colorgroup_rows.py`, gen#302, [docs/retail-color-group.md](retail-color-group.md); copied by no derived style), then the grocery styles (below, `grocery.py`, gen#154). Further styles are
derived from them, deterministically by `--seed`, and a smaller build is a prefix of a larger one.
The ten beauty depth types (mascara to sun cream, gen#214) are specs under `type_specs/` and are not derived from; see [retail-beauty-depth.md](retail-beauty-depth.md). The false nails (`type_specs/false_nails.py`, gen#751) are a spec on the same page.
Lingerie and swimwear that name their cups in the plural (`cups_plural_rows.py` and `swimwear_rows.py`, gen#508): thirteen bras (bralettes, sports bras, T-shirt bras) titled "... with Removable Cups", "Padded Cups" or "Moulded Cups", and four swimsuits and four bikini tops "with Padded Cups", so a bare *cups* with the policy off meets lingerie as well as drinkware (class 15). Each title is true to its record (`padding` for a bra, `padded` Yes for swimwear), none names drinkware, and none is copied by a derived style; `tests/test_retail_plural_cups_508.py`. The eight swimwear rows are in type specs; the thirteen bras are not, because `Bra` is one product type whose rows sit in `class_rows.py`, `variants.py` and the lingerie rows, and `test_a_spec_type_has_no_row_outside_its_spec_file` refuses a spec for a type with a row outside it: a spec for the thirteen alone fails, and moving every bra into one spec is a migration of its own.
Every top, dress and knit states a `neckline`, and boat and slash tops are held in depth with the neighbouring necklines (`neckline_rows.py`, gen#181; none is derived); see [retail-neckline-depth.md](retail-neckline-depth.md). A style word in a title (coat, shirt, maxi, polo) agrees with the neckline, length, sleeves and material; see [retail-garment-styles.md](retail-garment-styles.md).
The seven luggage and travel types (suitcase to neck pillow, gen#209) are specs under `type_specs/` too, filed under Home > Luggage & Travel and derived from since gen#1114; see [retail-luggage-209.md](retail-luggage-209.md).
Cleaning and beauty styles take a model from a family grammar, not a range name (gen#666, the `cleaning` and `beauty` modules of `line_grammar_families/`, after the sport, dress and appliance families of gen#662). The nine cleaning kinds (laundry detergent to toilet cleaner) and the seventeen beauty kinds (hand wash to perfume) lead their title with the brand and a model: a lead word of public listings (`cleaning.LEADS`: Keen, Total, Intense; `beauty.LEADS`: Lasting, Perfect, Renew), then the scent or shade and the kind: `Soapwell Keen Lemon Floor Cleaner`. A model is the lead word alone in both builds, with no sub-model or number: `Clearbrook Household Total Lemon Multi-Surface Cleaner` ([#851](retail-prototype/range-names-851.md)). A grocery care style is one scent, so the grocery build deals each family's `GROCERY_LEADS` too, and its brands reach their budgets on words alone. No lead word is a coined or place-like name, a first name or a brand word. The lead words are dealt over the brands that sell the family, so a word has one brand; the scale build deals the even words and the grocery build (`grocery.care_names`) the odd ones and `GROCERY_LEADS`, so the two never share one. The grocery cleaning and beauty families carry the same titles and a `Line` attribute for the model. The guards are in `tests/test_retail_scale_care_666.py` and `tests/test_care_words_666.py` and the mutants in `tests/review_662_mutants.py.txt`.
A kind of Home, Gifts, Garden or Toys names its model in a plain grammar (gen#664, one module per family in `line_grammar_families/`, found by walk, beside gen#662's sport, dress and appliance families): the brand, a plain lead word, then the kind, "Beam Fabric Shade Floor Lamp" (an authored model may add a sub-model word and a number; a derived one is the word alone, [#851](retail-prototype/range-names-851.md)). Each family has 20 lead words, none shared with another family, a first name, a place word or a brand, and `Deal` hands each brand its own, so a model belongs to one brand (gen#642). An authored row whose title opens on its model is put after its brand (`line_grammar.lead_with_brand`). `tests/test_retail_scale.py` holds the guards: every kind of the four departments has a family, and no title leads with its range name.
Each derived style gets a new range name and a brand from its type's pool. A range name has one
owner (gen#623, `range_ownership.py`): the pool of invented place words is dealt to the brands in a
seeded shuffle, split into a `scale` and a `grocery` half so the two builders never share a word, and
the row carries its name as a `Line` attribute. The scale half is dealt over an append-only roster
(gen#1052, `range_ownership.SCALE`): the 85 brands dealt before it keep their round-robin share, and a
brand new to the scale build is appended to `SCALE.added`, where it takes its own block of 35 names
from `ADDED_STEMS`, place words outside the shuffled pool. A new brand therefore moves no other
brand's range names and no style in another department; a brand off the roster is refused by name.
The base is dealt over the whole half less `SCALE.gaps`, the words skipped when it was dealt, so a
word reserved or excluded later (a brand's own word, an authored range, a `PRODUCT_WORDS` entry)
leaves only the brand that owned it (gen#1052 slice 2, `tests/test_range_deal_reserve_1052.py`).
The grocery half (`grocery.range_names`) is dealt the same way over `range_ownership.GROCERY`: its
45 base brands keep their share less `GROCERY.gaps`, and a grocery brand new to the build is
appended to `GROCERY.added`, where it takes a block of 66 names from `GROCERY_STEMS`, stems apart
from `ADDED_STEMS`, so no word goes to both a scale-appended and a grocery-appended brand (gen#1052
slice 3, `tests/test_range_deal_grocery_1052.py`). No title names another brand, and no brand is made of
product nouns; `scripts/review_range_names.py` counts all three classes (shared range word, foreign
brand in a title, product-phrase brand) plus the name-led titles that lack a Line, and reports 0. A
clothing or footwear range reads as a model, not a place word ([retail-line-grammar-663.md](retail-line-grammar-663.md)). It
also differs from its template and from every sibling in a value its title shows
or in its hero color family: a rename alone is not a style. When only the hero
color sets it apart, its title ends with that color ("..., Dark Indigo"), and
that hero is its only colorway. A
changed motif is redrawn in the picture and the title, and the description is
rebuilt around it; a "Shown in" color names the hero. It takes a subset
of the template's colorways and keeps the template's size run, and a count of
colorways its text states ("in 12 washes") is its own: "in one wash" for a
colorway alone. A changed value its SKUs also carry (a shoe's `upper_material`)
is rewritten on every SKU, and the style lists only the values its kept SKUs
hold (a shoe drops the `upper_material` entry of a material no kept SKU holds). Its price is
re-drawn inside its leaf's band, as a function of the values it changed (a
premium material costs more; a plate's price follows its material only where real plates price apart, bone china above porcelain above stoneware, melamine below and enamel as stoneware: the weights gen#229 widened only to draw plates apart are retired, since price separates no picture, gen#1023). A draw whose title or description contradicts an
attribute is refused, and `check_catalog` refuses such text too. The module
docstring has the rules. A description's closure and a style's pattern are held to its attributes ([gen#250](retail-attribute-text.md)). Today's templates run out at `ceiling` in
`retail_figures.figures()` (with and without the grocery styles), and the CLI exits 2 past that. Raise the ceiling with data: more title-visible
values per leaf, more colorways, and more templates.
`--flat PATH` also writes the flat file (one document per SKU, `ingredients` top-level on a
food SKU). `tests/test_retail_scale.py` holds it at the templates' SKUs plus 10,500 (its
`TARGET`, pinned to the template total so new templates never empty the
derived-style sample), and holds the ceiling's picture sharing at its cap too.

**One `pack_size` vocabulary for a count** (gen#246). A pack of identical or different items is
`Single` or `N pack` (`2 pack`, `4 pack`, `10 pack`) in every department: underwear, school,
home (dining chairs, tableware), grocery and the planted distractors alike, so the `pack_size`
facet lists one spelling. A title keeps natural wording ("Recycled Cotton Tea Towels, Set of 2"); the value
does not. A net weight or volume (`400g`, `4 x 35g`, `2 pint`, `12 inch`) is a measure and
stays. `tests/test_pack_size_values_246.py` reads every `pack_size` of the authored build.

**Each department has a floor of its own** (gen#220). At the ceiling, every department holds
at least `breadth_rows.DEPARTMENT_FLOOR` derivable styles (150; the smallest today is Beauty
at 163, since a shade became a SKU of its line, #851). It is a count per department, not a share of the total, so a batch PR that adds
types to one department (the Home, Clothing and other type batches, gen#196-#217) never lowers
another department's standing: do not add rows to an unrelated department to pass it.
`test_every_department_holds_its_floor_of_styles` holds the floor,
`test_the_department_floor_is_not_lowered` holds the floor itself at or above 150 (gen#234), and
`test_growing_one_department_never_starves_another` builds the ceiling with 200 more Home
templates and holds every other department at its floor. A batch that removes or narrows a
department's own rows below the floor still fails: raise that department with rows of its own.

### A feature's own section: `docs/retail-prototype/`

A feature that needs a reference section of its own writes it as a page in
[docs/retail-prototype/](retail-prototype/), one file per feature, named for its topic and issue
(Womens sizes above UK 16, Womens dresses in UK numeric sizes, large appliances and pack scale
are there). Every feature appended its section to the end of this page, so two features branched
from one `main` conflicted here; this page now gains no heading, and `scripts/check_no_registry_append.py` refuses a diff that adds one
(gen#513). `scripts/build_derived.py` writes the index of these pages, `docs/feature-pages.md`, into
the `derived` artifact, so a new page lists itself.
