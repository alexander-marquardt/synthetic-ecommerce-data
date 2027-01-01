"""The rows of ``docs/traps.md``: one :class:`Trap` per kind, in reading order (gen#1622).

A new kind of trap needs a row here whose ``covers`` names its register (:mod:`trap_registers`);
``tests/test_traps_1622.py`` fails until it has one. Then ``python -m synthetic_ecommerce_data.traps
--measure`` counts it and writes the page.

``query`` and ``finds`` are made up: every product named there is ours or nobody's. ``shops`` may
quote a public source, and only what that source says. Where none was found it is :data:`NONE`.
"""

# ruff: noqa: E501 -- prose rows read better whole than wrapped.

from __future__ import annotations

from dataclasses import dataclass

#: What ``shops`` says when no public example was found.
NONE = "No public example was found."

_WANDS = "[WANDS](https://github.com/wayfair/WANDS)"
_ESCI = "[Amazon's Shopping Queries paper](https://arxiv.org/abs/2206.06588)"
_BAYMARD = "[Baymard Institute's study of search queries](https://baymard.com/blog/ecommerce-search-query-types)"
_BATCH = (
    "retail-catalog-batch-1.md#text-match-decoys-for-the-color-category-and-audience-queries-gen294"
)
_APPAREL = "retail-catalog-batch-1.md#text-match-decoys-on-every-clothing-footwear-and-lingerie-type-gen311"
_CLASSES = "retail-prototype.md#observed-failure-classes-2-to-15-before-and-after-on-elasticsearch"
_PLANTED = "retail-prototype.md#planted-distractors-retail-prototype"
_GARDEN = "retail-garden.md#text-match-decoys"
_MENS = "retail-mens-depth.md#text-match-decoys-gen294"
_CROSS = "../README.md#cross-references-and-near-miss-threads"
_REALISM = "../README.md#realism"

#: The query groups of the page, with a query of each.
QUERY_GROUPS = {
    "Color": "red sofa",
    "Product type": "duvet",
    "Feature or material": "leather jacket",
    "Audience": "boys grey socks",
    "Brand or range": "carrot computer",
    "Size or specification": "m12 socket cap screws",
    "Food or ingredient": "red wine",
    "Theme, scent or gift": "dinosaur",
    "Price or pack": "5 pack socks",
    "Accessory or fit": "phone case",
    "Exclusion": "bacon without pork",
    "Spelling": "leggins",
}

#: The sections of the page.
SECTIONS = (
    "Titles that name something the product is not",
    "Names made of ordinary words",
    "Words with more than one meaning",
    "Near neighbors of the right product",
    "True sentences that match the wrong query",
    "Records that are missing, mixed or uneven",
)


@dataclass(frozen=True)
class Trap:
    """One kind of trap: a row of the summary table and a section of the page."""

    section: int
    name: str
    what: str
    query: str
    finds: str
    hurts: tuple[str, ...]
    shops: str
    docs: tuple[str, ...]
    covers: tuple[str, ...]


TRAPS = (
    # -- titles that name something the product is not
    Trap(0, "A color that belongs to a part",
         "The title names the color of a trim, a handle or a lid. The product itself is another color, and its color field says so.",
         "red sofa", "Blue 3 Seater Sofa with Red Piping", ("Color",),
         f"In {_WANDS}, the product search dataset Wayfair published from its own shop, product 35061 is a red chair whose title also says \"with gold legs\".",
         (_BATCH, _APPAREL),
         ("decoy_rows:1", "apparel:1", "knitwear:1", "mens_depth:1", "needs:1", "type_spec:1", "type_spec:4:color", "garden:secondary")),
    Trap(0, "An accessory named after the main product",
         "A cover, a hanger, a cleaning kit, a cushion or a toy has the searched product's name in its title. It is filed under its own category.",
         "blue sofa", "Blue Sofa Cover", ("Product type", "Accessory or fit"),
         f"{_WANDS} product 12277 is a clothes hanger titled \"stella metal kids hanger for dress/shirt/sweater\", and 40789 is a curtain titled \"imperial dress ... curtain panel\". {_ESCI} gives this kind of result its own label, Complement, with track pants for the query \"running shoes\" as the example.",
         ("retail-product-word-decoys.md", _BATCH, _PLANTED),
         ("decoy_rows:2", "product_words:category", "product_words:department", "type_spec:8", "garden:type", "decor", "distractors:Complements and accessories")),
    Trap(0, "An accessory titled with the device it fits",
         "A case or a charger names a phone in its title, because that is how a shopper checks it fits. A search for the phone finds more cases than phones.",
         "grapephone 15", "20W USB-C Wall Charger for GrapePhone 15", ("Product type", "Accessory or fit", "Brand or range"),
         f"{_BAYMARD} reports that 44% of the sites it tested have trouble with queries about compatibility: a search for a laptop's adapter on Dell's site showed irrelevant products first.",
         ("retail-electronics.md#a-makers-own-accessories-beside-compatible-ones-724",), ("compatible_with",)),
    Trap(0, "A tool or a spare named after the part it works on",
         "An industrial product has the searched part in its title because it drives, stores, pulls or repairs that part.",
         "hex nuts", "Nut Splitter for Hex Nuts", ("Product type", "Accessory or fit"),
         f"{_WANDS} product 15337 is a \"universal washing machine/dryer burner/burner cover\": a part, with two appliances in its title.",
         ("adding-a-type.md#a-decoy-for-an-industrial-seed-query-462",), ("seed_decoys",)),
    Trap(0, "A compound name that holds another product's name",
         "One product's ordinary name contains another's: a shirt dress is a dress, and a shirt collar jumper is a jumper.",
         "shirt", "White Shirt Dress", ("Product type",),
         "A [shirtdress](https://en.wikipedia.org/wiki/Shirtdress) is a dress that borrows details from a shirt. "
         f"{_WANDS} product 341 is titled \"console table sideboard for entryway sofa table\": one table, three furniture names.",
         (_APPAREL, _MENS), ("apparel:2", "knitwear:2", "mens_depth:2", "needs:2", "type_spec:2")),
    Trap(0, "A hammer named for another kind of hammer",
         "The series name in an industrial title is another product's type word.",
         "claw hammer", "Claw Series Ball Pein Hammer", ("Product type",),
         NONE, ("adding-a-type.md#several-kinds-under-one-node-the-hammers-305",), ("hammers:0",)),
    Trap(0, "A material or feature that is named but absent",
         "The title names a material or a feature only to say that the product imitates it or does without it.",
         "leather jacket", "Black Leather-Look Jacket", ("Feature or material", "Exclusion"),
         f"{_WANDS} holds a \"faux leather armchair\" (1230) a \"wood look porcelain\" tile (12796) and a plant pot \"without saucer\" (9497). In the United States the [Federal Trade Commission's leather guides](https://www.law.cornell.edu/cfr/text/16/24.2) ask sellers to disclose that a leather lookalike is not leather, so the word has to be there.",
         (_APPAREL, _GARDEN),
         ("apparel:4", "knitwear:4", "mens_depth:4", "needs:4", "type_spec:4", "garden:absent", "hammers:2")),
    Trap(0, "A title that names a sibling audience",
         "The title mentions the version made for someone else: boyfriend jeans are women's jeans.",
         "mens jumper", "Womens Navy Boyfriend Jumper", ("Audience",),
         "Wikipedia's article on [jeans](https://en.wikipedia.org/wiki/Jeans) lists boyfriend jeans, a women's style named as if borrowed from a man.",
         (_APPAREL, _BATCH), ("decoy_rows:3", "apparel:3", "knitwear:3", "type_spec:3")),
    Trap(0, "A word used in passing",
         "A range, a place or a pattern has a product word or a color word in its name, and the word says nothing about the product.",
         "red lawn mower", "Red Harrier Lawn Mower, which is green", ("Product type", "Color", "Feature or material"),
         f"{_WANDS} product 2022 is a mattress called \"white noise\", and 2911 is a set of shower curtain hooks called \"black bear lodge\".",
         (_APPAREL, _GARDEN, "retail-neckline-depth.md#words-and-decoys"),
         ("apparel:6", "knitwear:6", "mens_depth:6", "needs:6", "type_spec:6", "garden:incidental", "hammers:4", "neckline")),
    Trap(0, "A line named for a fit it does not have",
         "Jeans are sold by fit. A line name with a fit word in it makes straight jeans look like balloon jeans.",
         "balloon jeans", "Balloon Lane Straight Jeans", ("Feature or material",),
         NONE, (_APPAREL,), ("apparel:8",)),
    # -- names made of ordinary words
    Trap(1, "A brand that holds a color or product word",
         "The brand is a color, a fruit, a tool or a material, so its name matches queries about all of its products.",
         "yellow wine", "Yellow Skerry Merlot, a red wine", ("Color", "Brand or range", "Product type"),
         "[Yellow Tail](https://en.wikipedia.org/wiki/Yellow_Tail_(wine)) sells red wines such as Shiraz and Merlot, and [Green Giant](https://en.wikipedia.org/wiki/Green_Giant) sells corn as well as peas.",
         ("retail-color-word-brands.md", _APPAREL, "retail-prototype/amish-oats-1380.md", "retail-prototype/silver-chef-1380.md", "retail-prototype/cotton-plant-milk-1380.md", "../README.md#brands"),
         ("brand:color", "brand:fruit", "brand:ordinary", "apparel:7", "knitwear:7", "mens_depth:7", "needs:7", "type_spec:7", "product_words:color")),
    Trap(1, "A product line with a color in its name",
         "The color is the name of the range. The product, or what is in the bottle, is another color.",
         "white beer", "Belgian White Wheat Beer, which is gold", ("Color", "Brand or range"),
         f"{_WANDS} product 39886 is the \"white river\" bedding set, and its color field says blue and brown.",
         ("retail-color-word-brands.md",), ("line:color",)),
    Trap(1, "A name that says \"without\" or \"no\"",
         "The brand or the line holds a word that usually excludes something, so a search engine that understands \"without\" can throw away the very brand the shopper typed.",
         "without the pig", "Without the Pig Plant-Based Smoky Bacon Rashers", ("Exclusion", "Brand or range"),
         "[I Can't Believe It's Not Butter!](https://en.wikipedia.org/wiki/I_Can%27t_Believe_It%27s_Not_Butter!) is a brand of spread. "
         f"{_ESCI} sampled queries that exclude something, such as \"energy bar without nuts\", because they are difficult.",
         ("retail-without-word-names.md",), ("brand:without", "line:without")),
    Trap(1, "A name that is misspelled on purpose",
         "The brand is spelled wrong on purpose. Correcting the query hides the brand, and leaving it alone fails the shopper who made a typing error.",
         "leggins", "Leggins & Co Ribbed Leggings", ("Spelling", "Brand or range"),
         "Wikipedia's article on [sensational spelling](https://en.wikipedia.org/wiki/Sensational_spelling) lists Krispy Kreme, Froot Loops and Blu-ray.",
         ("retail-prototype/misspelled-words-944.md",), ("brand:misspelled",)),
    Trap(1, "One film or book name on many kinds of product",
         "The mugs, pajamas and party goods of one film all answer to its name, so a search for the name returns everything and a search for a mug of it needs both words. Some titles leave the name out, and it is then only in the description.",
         "barry plotter", "Talking Scarecrow Building Set, 60 Pieces", ("Theme, scent or gift", "Brand or range"),
         f"{_WANDS} products 614 to 625 are cardboard figures from Star Wars, and 9611 is a \"sesame street kids desk chair\": one franchise across unrelated product types.",
         ("retail-prototype/kids-films-887.md", "retail-prototype/barry-plotter-925.md"), ("franchise:films", "franchise:barry-plotter")),
    # -- words with more than one meaning
    Trap(2, "One word, two departments",
         "A washer is a laundry machine and a flat metal ring. A range is a cooker and a distance. Cups are for tea and are part of a bra. Products of every meaning are counted here.",
         "washer", "Flat Washer, M8", ("Product type",),
         "Wikipedia keeps a [list of the things called a washer](https://en.wikipedia.org/wiki/Washer), from the hardware to the laundry machine. "
         f"{_WANDS} product 7991 is a cabinet handle called a \"cup pull\".",
         ("retail-prototype/clash-queries-1116.md", _CLASSES), ("clash:washer", "clash:dryer", "clash:range", "clash:iron", "clash:freezer", "class_rows:15")),
    Trap(2, "A video game named after ordinary goods",
         "A game's title is made of words another department sells under.",
         "garden party", "Garden Party, a video game", ("Product type",),
         "[Lawn Mowing Simulator](https://store.steampowered.com/app/1480560/) is a video game on Steam.",
         ("retail-prototype/video-games-1120.md",), ("video_game:titles",)),
    Trap(2, "A color word that is also a product or a shade",
         "Cream is a color and a cosmetic. Warm white is a light and a paint shade.",
         "face cream", "Cream Face Cloths 4 Pack", ("Color", "Product type"),
         f"{_WANDS} product 23101 is a \"blue crab\" condiment set whose color field says green.",
         (_BATCH, _CLASSES), ("decoy_rows:4", "class_rows:12")),
    Trap(2, "A food word that is a scent",
         "Lemon is a fruit, and it is the smell of a shower gel and a floor cleaner.",
         "lemon", "Lemon & Bergamot Shower Gel", ("Food or ingredient", "Theme, scent or gift"),
         f"{_WANDS} product 38572 is a \"lemon certified essential oil\".",
         (_PLANTED,), ("collision_words",)),
    Trap(2, "A food word that is a flavor, a print or a color",
         "The word is printed on a dress, baked into a cake, or is the color orange.",
         "oranges", "Oranges Print Tea Towels, Set of 2", ("Food or ingredient", "Color"),
         f"{_WANDS} product 21245 is an outdoor pillow called \"lemon seaweed\", in blue, orange and gold.",
         (_PLANTED, _CLASSES), ("distractors:Print, flavour and scent words", "distractors:Fruit words as prints and colors", "class_rows:11")),
    Trap(2, "A fresh food named inside another product",
         "The plural a shopper types for fresh fruit or vegetables is in the title of a juice, a snack or a sweet.",
         "bananas", "Milk Chocolate Covered Bananas", ("Food or ingredient",),
         f"{_WANDS} product 7835 is a kitchen mat called \"lovely lemons\".", ("retail-catalog-batch-1.md#fresh-plurals-a-raw-oranges-is-not-too-clean-gen445-class-9",), ("decoy_rows:9",)),
    Trap(2, "An ingredient phrase inside another food",
         "Red wine vinegar is not red wine, and ginger beer is not beer.",
         "red wine", "Red Wine Vinegar, 500ml", ("Food or ingredient",),
         f"[Wine vinegar](https://en.wikipedia.org/wiki/Vinegar) is made from red or white wine. In {_WANDS}, product 14252 is a \"red wine on linen\" wall picture.",
         ("retail-catalog-batch-1.md#fresh-plurals-a-raw-oranges-is-not-too-clean-gen445-class-9", _CLASSES), ("decoy_rows:10", "class_rows:10")),
    Trap(2, "A theme word on everything but the toy",
         "Dinosaur pajamas match a search for a dinosaur as well as the toy does.",
         "dinosaur", "Kids' Dinosaurs Print Pyjamas", ("Theme, scent or gift", "Product type"),
         f"{_WANDS} holds a dinosaur sheet set (195), a dinosaur mug (3754) and a dinosaur drawer knob (4201).",
         (_PLANTED,), ("distractors:Motif words on kids' clothes",)),
    Trap(2, "A gift word on a product that is packed as a gift",
         "\"Gift bag\" means wrapping to one shopper and a filled bag of soap to another.",
         "gift bag", "Bath & Body Gift Bag", ("Theme, scent or gift", "Product type"),
         f"{_WANDS} product 8450 is a jewelry cabinet with \"christmas gift\" in its title.",
         (_PLANTED,), ("distractors:Gift words on gift-packed products",)),
    Trap(2, "A two-word color split into words",
         "Rose gold is one color. Matched word by word, it finds roses and gold.",
         "rose gold", "White Rose Bouquet with Gold Foliage", ("Color",),
         f"{_WANDS} product 2092 is a \"rose gold desk lamp\", and 827, \"emilee-rose\", is a bed.",
         (_CLASSES,), ("class_rows:14",)),
    Trap(2, "A true match that looks like a trap",
         "Green tea and red velvet cake are named with a color word and are what the shopper wants. A repair that distrusts every color word loses them.",
         "green tea", "Green Tea, 40 Bags", ("Color", "Food or ingredient"),
         f"{_WANDS} has many \"blackout\" curtains, product 101 among them: the word holds a color and names what the curtain does.",
         (_BATCH,), ("decoy_rows:5",)),
    # -- near neighbors of the right product
    Trap(3, "Sibling types that share a word",
         "A mattress protector is not a mattress topper, and a duvet cover is not a duvet.",
         "mattress topper", "Deep Fill Mattress Topper Protector", ("Product type",),
         f"{_WANDS} holds a \"polyester pad mattress\" (1278) and a \"mattress pad\" (1982): the first is a mattress, the second goes on top of one.",
         (_CLASSES, _PLANTED), ("class_rows:2", "distractors:Bedding types")),
    Trap(3, "A related style with better sales",
         "Barrel jeans are close to balloon jeans and sell more. A synonym list that is too broad, with a boost for bestsellers, puts them first.",
         "balloon jeans", "High Rise Barrel Jeans", ("Feature or material",),
         NONE, (_CLASSES,), ("class_rows:3",)),
    Trap(3, "Near misses in neckline, pattern or audience",
         "The product is right in every way but one: a high neck for a boat neck, a plain jacket for a checked one, a baby's size for an adult's.",
         "womens boat neck top", "Womens High Neck Ribbed Top", ("Feature or material", "Audience"),
         f"{_BAYMARD} reports that 39% of the sites it tested have trouble with queries that ask for a feature.",
         (_CLASSES,), ("class_rows:4", "class_rows:5")),
    Trap(3, "A size range or a sale that the words do not state",
         "\"Petite\" is a range of sizes and \"sale\" is a price. Few titles say either.",
         "petite sale", "Wide Leg Trousers, at full price", ("Size or specification", "Price or pack"),
         f"{_WANDS} product 1200 is a patio furniture set whose title says \"on clearance\": the state of a price, written into a name.",
         (_CLASSES,), ("class_rows:6", "class_rows:7")),
    Trap(3, "A pack count written many ways",
         "The count is in the title as \"5 Pack\", \"Pack of 5\" or \"Set of 5\", and a pack of 3 or 7 matches nearly as well.",
         "5 pack socks", "Cotton Rich Socks 7 Pack", ("Price or pack",),
         f"{_WANDS} titles write \"set of two\" (5125), \"6- pack\" (33695) and \"12 piece\" (24481).",
         (_CLASSES,), ("class_rows:9",)),
    Trap(3, "A size word that is not the product's size",
         "\"Single\" is a bed size. It is also one cube, one pair or one seat.",
         "single bed", "Single Cube Chairbed", ("Size or specification",),
         f"{_WANDS} product 6 is a \"single bathroom vanity\", and 78 is a \"tv stand for tvs up to 55''\", where the size is the television's.",
         (_CLASSES,), ("class_rows:13",)),
    Trap(3, "A kit that holds the part",
         "An assortment kit lists many sizes, so it matches a search for any one of them. The shopper wants a box of one size.",
         "m6 socket cap screws", "Socket Head Cap Screw Assortment Kit, 240 pcs", ("Size or specification", "Price or pack"),
         NONE, ("../README.md#assortment-kits",), ("kits",)),
    Trap(3, "A thread that is nearly the right one",
         "M12x1.5 and M12x1.75 share a diameter and do not fit each other. The fine thread turns up beside the common coarse one.",
         "m12 x 1.75 bolt", "Hex Head Bolt: M12x1.5 Thread", ("Size or specification",),
         "The standard itself has both: the tables in Wikipedia's article on the [ISO metric screw thread](https://en.wikipedia.org/wiki/ISO_metric_screw_thread) give M12 a coarse pitch and fine pitches of 1.5 and 1.25 mm.",
         (_CROSS,), ("near_miss_thread",)),
    Trap(3, "A category with very few products",
         "Fewer than ten products sit in the category, so the page fills up with something else.",
         "telephoto lens", "a page with a few lenses, then camera bags", ("Product type",),
         NONE, ("retail-thin-leaves.md",), ("category:thin",)),
    # -- true sentences that match the wrong query
    Trap(4, "A word that only the description holds",
         "The description mentions a color, a material or a feature that the product does not have as such: a shade it goes with, or what it was inspired by.",
         "ivory jumper", "Womens Moonbeam Jumper", ("Color", "Feature or material"),
         f"The description of {_WANDS} product 529, a pillow cover, says it is suitable for a sofa and a bed.",
         (_MENS, _GARDEN), ("knitwear:5", "mens_depth:5", "needs:5", "type_spec:5", "type_spec:7:text", "garden:shade")),
    Trap(4, "A word that only the ingredients hold",
         "The word is in the list of ingredients of a product a shopper would not call by it.",
         "oranges", "Earl Grey Tea, 40 Bags", ("Food or ingredient",),
         NONE,
         (_BATCH,), ("decoy_rows:7",)),
    Trap(4, "Another maker's brand in the text",
         "A product says which brand it fits or was tested with, so it matches a search for that brand.",
         "knacks trainers", "Trainer Cleaning Kit, safe on Knacks and other trainers", ("Brand or range", "Accessory or fit"),
         f"{_BAYMARD} describes the same difficulty for accessories: the shopper's query holds the brand of the device, not of the accessory.",
         ("retail-knacks.md", "retail-electronics.md#decoys"), ("knacks", "type_spec:7:maker")),
    Trap(4, "Sizes the product does not fit",
         "The text warns the buyer off: \"Not for M10 or M16 threads.\" A search for M10 finds it.",
         "m10 bolt", "an M12 bolt that says \"Not for M10 or M16 threads.\"", ("Size or specification", "Exclusion"),
         f"The description of {_WANDS} product 20983, a small crib sheet, says it \"will not fit on a standard size crib mattress\".",
         ("copy-noise.md",), ("noise:negative",)),
    Trap(4, "Sizes the product is also sold in",
         "The text lists the other sizes, so one size's record matches a search for another.",
         "m8 lock nut", "an M12 lock nut that says \"Also available in M8 / M10 sizes.\"", ("Size or specification",),
         f"The description of {_WANDS} product 253, an ottoman, says it is \"also available in lounge chair and dining chair\".",
         ("copy-noise.md",), ("noise:also_available",)),
    Trap(4, "The same size in the other unit",
         "The text adds the size in inches to a metric product, rounded, or the other way round. The rounded figure is a real size of another product.",
         "15/32 drill bit", "a 12 mm drill bit that says \"12mm (approx. 15/32\")\"", ("Size or specification",),
         f"The description of {_WANDS} product 529, a pillow cover, gives \"18 x 18 inch / 45 x 45cm\".",
         ("copy-noise.md",), ("noise:unit_equivalent",)),
    Trap(4, "The parts that go with it",
         "A hex key names the screws it drives, a nut the bolts it fits, and a drill the thread it prepares. All of them match a search for the screw.",
         "m12 socket cap screws", "Hex Key: 10mm, \"For M12 socket head cap screws\"", ("Product type", "Accessory or fit", "Size or specification"),
         f"{_WANDS} products 87 to 91 are rugs whose descriptions say what the rug \"pairs well with\".",
         (_CROSS, "copy-noise.md"),
         ("compat:hex_key", "compat:drive", "compat:tap", "compat:drill", "compat:nut", "compat:washer", "noise:fit_or_pairing", "noise:application")),
    Trap(4, "Materials the product is not made of",
         "The text says what the part is not (\"not stainless\"), or what a tool is meant to cut.",
         "stainless hex nuts", "a nut that says \"Zinc-plated steel (not stainless).\"", ("Feature or material", "Exclusion"),
         f"{_WANDS} product 21438 is a \"no infusions\" mattress: the title names what has been left out.",
         ("copy-noise.md",), ("noise:material_contrast", "noise:work_material")),
    Trap(4, "An equivalent standard or a grade it is compared with",
         "The text names a second standard for the same part, or a weaker grade that this one beats.",
         "class 8.8 bolts", "a bolt that says \"Higher strength than Class 8.8.\"", ("Size or specification",),
         "Fastener suppliers print such tables: [TR Fastenings](https://www.trfastenings.com/knowledge-base/engineering-data/fastener-standards) lists DIN 912 beside ISO 4762 and BS 4168, and warns that dimensions often differ between standards.",
         ("copy-noise.md",), ("noise:standards",)),
    # -- records that are missing, mixed or uneven
    Trap(5, "An attribute that is left out",
         "The product has the property and its record does not say so. A filter on that attribute drops the product.",
         "carbide end mill", "nothing: a carbide end mill whose record has no material", ("Feature or material", "Size or specification"),
         "The [OpenTag paper](https://arxiv.org/abs/1806.01264) starts from product catalogs that \"often have missing values for many attributes of interest\".",
         (_REALISM,), ("change:dropped", "change:shortened")),
    Trap(5, "A size left out of the title",
         "A product is sold in several sizes, and one of them has a title that does not say which it is.",
         "2 inch masonry nail", "nothing: the 2 inch nail is titled \"Masonry Nail: 100 Pk\"", ("Size or specification",),
         "Google's [rules for product titles](https://support.google.com/merchants/answer/6324415) have to ask sellers to add the details that tell one variant from another.",
         ("../README.md#brand-voice-titles-and-descriptions",), ("title:no-size",)),
    Trap(5, "A title that names more than one size",
         "A title gives a diameter and a length, so the right number can be the wrong dimension.",
         "1/2 end mill", "End Mill: 1/4\" Dia, 1/2\" LOC", ("Size or specification",),
         f"{_WANDS} product 16 is a molding titled \"6'' h x 94'' w x 1 3/4'' d crown\": three numbers, and a search for one of them cannot tell which dimension it found.",
         ("../README.md#brand-voice-titles-and-descriptions",), ("title:two-sizes",)),
    Trap(5, "One size in two roles",
         "The shank is the part of a cutting tool that the machine holds. On many end mills it is as thick as the cutter, so one number is right twice, and on the others the number matches the wrong part. The products counted are those where the two are equal.",
         "1/2 end mill", "an end mill with a 3/4\" cutter on a 1/2\" shank", ("Size or specification",),
         "Wikipedia's article on the [drill bit shank](https://en.wikipedia.org/wiki/Drill_bit_shank) describes shanks of the drill's own diameter and reduced shanks that are narrower.",
         (_REALISM,), ("stats:shank == cutting diameter",)),
    Trap(5, "Inches and millimeters in one record",
         "One dimension is in inches and the next in millimeters.",
         "12 mm bore", "a product with its bore in mm and its width in inches", ("Size or specification",),
         f"In {_WANDS}, 128 descriptions give both centimeters and inches.",
         (_REALISM,), ("stats:unit mixing within one record", "change:restated")),
    Trap(5, "Units spelled differently by each brand",
         "One brand writes 3/8\", the next 3/8 in and the third 3/8 in. with a period, for the same size.",
         "3/8 in drill bit", "nothing from the brand that writes 3/8\"", ("Size or specification",),
         f"{_WANDS} titles write 33'' and \"15 in\" (36) and \"12 ft.\" {_BAYMARD} reports that 54% of the sites it tested have trouble with abbreviations and symbols, the inch sign among them.",
         ("data-model.md",), ("feed_style",)),
    Trap(5, "A value listed twice",
         "The same attribute name and value are on the product twice. A filter that shows how many products have each value can count it twice.",
         "iso 4762 screws", "a screw that lists ISO 4762 twice, so the filter's count is too high", ("Size or specification",),
         f"In {_WANDS}, 148 products repeat an attribute's name and value: recliner 483 lists its polyurethane foam filling twice.",
         (_REALISM,), ("change:repeated",)),
    Trap(5, "A shade code where a color should be",
         "Foundation is sold as 6N or Porcelain and has no color at all, so a color filter drops it.",
         "foundation for medium skin", "Liquid Foundation, in shade 6N", ("Color",),
         NONE, ("retail-shades.md",), ("color:shade-code",)),
    Trap(5, "A shade that is nearly the color",
         "Cream, ivory and ecru are white to many shoppers. The record gives the shade and nothing ties it to white.",
         "white jumper", "a jumper in Ivory", ("Color",),
         "Farrow & Ball's [Elephant's Breath](https://www.farrow-ball.com/paint/elephants-breath) is a gray paint, and its name does not say so. "
         f"Shops are uneven about the property itself: in {_WANDS}, of 498 products classed as sofas, 489 have an attribute about color and 3 have one called just \"color\".",
         ("retail-color-group.md",), ("color:near-white",)),
)  # fmt: skip

#: Registers that are no trap in the published catalogue, each with the reason.
NOT_TRAPS = {
    "decoy_rows:0": "the true hits written beside the decoys, to be found and not avoided",
    "stats:length of cut > overall length": "held at zero on purpose (#404)",
    "stats:angle attribute carries a length unit": "held at zero on purpose (#404)",
    "stats:declared system contradicts value units": "held at zero on purpose (#404)",
    "stats:image reference missing": "held at zero on purpose: every product has a picture",
    "stats:image id is shared, not the product's own": "held at zero on purpose: every SKU has its own picture",
    "stats:title label truncated": "no title is cut short",
    "stats:title dimension token unlabelled": "counts draft titles; no published title has a bare size (#937)",
    "stats:title dimension token is not the primary dimension": "counts draft titles; the published ones are counted as titles that name more than one size",
    "stats:parent repeats a (name, value) pair": "the same products as a value listed twice",
    "stats:attributes per record (mean)": "a mean, not a defect",
}
