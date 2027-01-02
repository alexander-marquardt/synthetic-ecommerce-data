"""The pantry family of the line grammar: the food kinds that are neither a drink nor alcohol
(gen#665, gen#513).

A model is a plain own-label word (``Finest``, ``Basics``) and an optional style word of the kind
(``STYLES``), then the product, e.g. "Hollin Finest Slow Cooked Strawberry Jam 340g". The lead
words are plain adjectives, kept disjoint from every other vocabulary on purpose, not a quoted
list: only "Finest", "Basics", "Value" and "Choice" are real own-label tiers of public grocery
listings. A word is no name, no place and no brand-like coinage, and none is in a food title, a
description, a flavor, a brand, another family's vocabulary or the first word of any other
product's title. A food model never carries a number, and a style word states no fact a recipe
would have to back: an ingredient or a claim is the title's ending, read from the product's own
label list (:mod:`food_title_words`, gen#729).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_snack_gap_families import SNACK_GAP_STYLES

KINDS = (
    "Baby Food", "Battered Fish", "Biscuit", "Biscuits", "Bread", "Brownie Mix", "Butter & Spreads",
    "Cake", "Pie",
    "Cereal", "Cereal Bar", "Cheese", "Chips", "Chocolate Bar", "Chocolate Box",
    "Christmas Pudding", "Chutney", "Cookies", "Crisps", "Dip", "Doughnut", "Easy Peelers",
    "Festive Bake", "Fish", "Free From Snack", "Flour", "Fresh Fruit", "Fresh Vegetables",
    "Frozen Vegetables", "Fruit", "Granola", "Hamper", "Honey", "Ice Cream", "Jam", "Lemons",
    "Letterbox Gift", "Meat", "Meat Alternative", "Nuts & Popcorn", "Olive Oil", "Oranges",
    "Panettone", "Pasta",
    "Pickle", "Pizza", "Porridge", "Potatoes", "Ready Meal", "Rice & Grains", "Sandwich",
    "Sauce",
    "Seasoning", "Snack Bar", "Soup", "Spread", "Sugar", "Sweets", "Tinned Food", "Vinegar",
    "World Food", "Yogurt", "Eggs", "Cream", "Pastries", "Bagels", "Flatbreads", "Prepared Salad",
    "Burgers", *SNACK_GAP_STYLES,
)  # fmt: skip
#: The lead words of the scale build.
LEADS = (
    "Sunday", "Weekday", "Basics", "Value", "Steady", "Plenty", "Bountiful", "Kindly",
    "Heartfelt", "Wholefood", "Unfussy",
)  # fmt: skip
#: The lead words of the grocery build: disjoint from ``LEADS``, so one word belongs to one
#: brand across both builds (gen#642).
GROCERY_LEADS = (
    "Trusty", "Humble", "Generous", "Fair", "Honest", "Tasty", "Savoury", "Hearty",
    "Proper", "Plentiful", "Simply", "Gourmet", "Deli", "Artisan", "Rustic", "Supreme",
    "Wholesome", "Wholehearted", "Finest", "Pleasant", "Choice", "Homestyle", "Reliable",
    "Authentic", "Prime", "Dependable", "Cherished",
)  # fmt: skip
_BAKED = (
    "Bakery Style", "Hand Finished", "Light & Fluffy", "Extra Moist", "Home Baked Style",
    "Celebration", "Tray Baked", "Layered",
)  # fmt: skip
#: Words that read true of a sweet pie and a savoury one alike (gen#1460).
_PIE = (
    "Bakery Style", "Hand Finished", "Home Baked Style", "Traditional", "Deep Filled",
    "Oven Baked", "Slow Baked", "Hand Crimped",
)  # fmt: skip
_BISCUIT = (
    "Hand Baked", "Bakery Style", "Extra Crunchy", "Thin & Crispy", "Melt Away",
    "Twice Baked", "Oven Baked", "Soft Baked", "Slow Baked", "Lightly Baked",
)  # fmt: skip
_BAR = (
    "Chewy", "Extra Chewy", "Extra Crunchy", "Oven Baked", "Soft Baked", "Lunchbox", "On the Go",
    "Lightly Toasted", "Slow Toasted", "Hand Baked",
)  # fmt: skip
_FESTIVE = (
    "Hand Wrapped", "Traditional", "Bakery Style", "Hand Finished", "Celebration", "Luxury",
    "Family Recipe", "Seasonal",
)  # fmt: skip
_GIFT = (
    "Luxury", "Indulgent", "Thoughtful", "Celebration", "Hand Packed", "Seasonal", "Treasured",
)  # fmt: skip
_FRUIT = (
    "Hand Picked", "Sun Ripened", "Naturally Ripened", "Hand Selected", "Seasonal",
    "Carefully Graded",
    "Farm Picked", "Just Picked", "Market Selected",
)  # fmt: skip
_VEGETABLE = (
    "Hand Picked", "Farm Picked", "Just Picked", "Seasonal", "Field Grown", "Hand Selected",
    "Market Selected", "Freshly Harvested",
)  # fmt: skip
#: Kind -> the style words a model of it may carry after its lead word ("Finest Greek Style"):
#: words a shelf label uses, one row per kind, so "Greek Style" never reaches the crisps.
STYLES = {
    "Eggs": (
        "Farm Fresh", "Hand Collected", "Breakfast", "Farmhouse", "Family", "Hillside",
        "Meadow Laid",
    ),
    "Cream": (
        "Farmhouse", "Silky", "Velvety", "Farm Fresh", "Traditional", "Pouring Style",
        "Rich & Smooth",
    ),
    "Pastries": (
        "Patisserie Style", "Hand Finished", "Hand Folded", "Flaky", "Golden Baked", "Cafe Style",
        "Oven Baked",
    ),
    "Bagels": (
        "New York Style", "Chewy", "Kettle Boiled", "Bakeshop Style", "Hand Rolled", "Oven Baked",
        "Breakfast",
    ),
    "Flatbreads": (
        "Stonebaked", "Hand Stretched", "Soft Baked", "Family", "Home Style", "Pillowy",
        "Lightly Baked",
    ),
    "Prepared Salad": (
        "Hand Tossed", "Freshly Made", "Chunky", "Home Style", "Sharing", "Chef Prepared",
        "Small Batch",
    ),
    "Burgers": (
        "Chargrill Style", "Hand Pressed", "Extra Thick", "Steakhouse Style", "Butcher Style",
        "Sharing", "Home Style",
    ),
    "Baby Food": (
        "First Tastes", "Smooth Blend", "Gentle Blend", "Slow Cooked", "Little Bites",
        "Tiny Tastes", "Steam Cooked", "Soft Mash",
    ),
    "Battered Fish": (
        "Extra Crunchy", "Light & Crunchy", "Thick Cut", "Seaside Style", "Pub Style", "Chunky",
        "Flaky", "Crunchy Coated",
    ),
    "Biscuit": _BISCUIT,
    "Biscuits": _BISCUIT,
    "Bread": (
        "Farmhouse", "Thick Sliced", "Medium Sliced", "Stonebaked", "Bakery Style", "Crusty",
        "Slow Proved", "Hand Shaped", "Oven Bottom",
    ),
    "Brownie Mix": (
        "Bakery Style", "Home Baking", "Bake Day", "Weekend Baking", "Extra Chewy", "Tray Baked",
        "Family Recipe", "Extra Rich",
    ),
    "Butter & Spreads": (
        "Farmhouse", "Country Style", "Traditional", "Lightly Whipped", "Soft & Creamy",
        "Extra Creamy", "Easy Spreading", "Home Style",
    ),
    "Cake": _BAKED,
    "Pie": _PIE,
    "Cereal": (
        "Extra Crunchy", "Oven Baked", "Lightly Toasted", "Slow Toasted", "Breakfast Style",
        "Hand Baked",
    ),
    "Cereal Bar": _BAR,
    "Cheese": (
        "Farmhouse", "Hand Crafted", "Traditional", "Hand Cut", "Slow Matured", "Small Batch",
        "Hand Made", "Cave Aged", "Vintage",
    ),
    "Chips": (
        "Skin On", "Extra Crispy", "Thin Cut", "Thick Cut", "Shoestring", "Seasoned", "Home Style",
        "Oven Ready",
    ),
    "Chocolate Bar": (
        "Single Origin", "Luxury", "Stoneground", "Belgian Style", "Swiss Style", "Indulgent",
        "Rich", "Slow Conched",
    ),
    "Chocolate Box": (
        "Luxury", "Assorted", "Indulgent", "After Dinner", "Celebration", "Belgian Style",
        "Swiss Style", "Hand Finished",
    ),
    "Christmas Pudding": (
        "Matured", "Slow Steamed", "Traditional", "Family Recipe", "Vintage", "Rich",
        "Old Fashioned", "Hand Stirred",
    ),
    "Chutney": (
        "Chunky", "Slow Cooked", "Rich", "Hand Packed", "Small Batch", "Tangy", "Sticky",
        "Old Fashioned",
    ),
    "Cookies": _BISCUIT,
    "Crisps": (
        "Double Fried", "Slow Fried", "Lightly Fried", "Extra Crunchy", "Extra Thick",
        "Thick Sliced", "Wafer Thin", "Thin & Crispy", "Pub Style", "Sharing", "Double Crunch",
        "Moreish",
    ),
    "Doughnut": (
        "Bakery Style", "Hand Finished", "Light & Fluffy", "Soft & Fluffy", "Fairground Style",
        "Hand Rolled", "Pillowy", "Melt Away",
    ),
    "Easy Peelers": _FRUIT,
    "Festive Bake": _FESTIVE,
    "Fish": (
        "Line Caught", "Skin On", "Hand Filleted", "Fishmonger's Cut", "Day Boat", "Deep Sea",
        "Pin Boned", "Oven Ready",
    ),
    "Free From Snack": (
        "Bakery Style", "Soft Baked", "Oven Baked", "Lunchbox", "Light & Crispy", "Hand Baked",
        "Thin & Crispy", "Lightly Baked",
    ),
    "Flour": (
        "Home Baking", "Cupboard Staple", "Larder Staple", "Bake Day", "Cake Making",
        "Scone Making", "Weekend Baking", "Everyday Baking",
    ),
    "Fresh Fruit": _FRUIT,
    "Fresh Vegetables": _VEGETABLE,
    "Frozen Vegetables": (
        "Home Style", "Farm Picked", "Steam Ready", "Quick Cook", "Field Picked", "Hand Selected",
        "Microwave Ready", "Extra Tender",
    ),
    "Fruit": _FRUIT,
    "Granola": (
        "Oven Baked", "Slow Baked", "Hand Baked", "Breakfast Style", "Big Clusters",
        "Family Size", "Bowl Ready", "Home Made",
    ),
    "Hamper": _GIFT,
    "Honey": (
        "Raw", "Beekeeper's", "Pure", "Lightly Filtered", "Golden", "Breakfast", "Homely",
    ),
    "Ice Cream": (
        "Soft Scoop", "Luxury", "Gelato Style", "Slow Churned", "Rich & Creamy", "Smooth & Creamy",
        "Indulgent", "Parlor Style", "Extra Creamy", "Italian Style", "Double Churned",
    ),
    "Jam": (
        "Slow Cooked", "Small Batch", "Hand Stirred", "Old Fashioned", "Country Style",
        "Home Style", "Preserving Pan", "Open Pan",
    ),
    "Lemons": _FRUIT,
    "Letterbox Gift": _GIFT,
    "Meat": (
        "Butcher's Cut", "Hand Prepared", "Farm Assured", "Traditional", "Extra Tender",
        "Outdoor Reared", "Slow Reared", "Family Farmed", "Hand Selected",
    ),
    "Meat Alternative": (
        "Plant Powered", "Smoky", "Herby", "Meat Free", "Protein Packed", "Chef's Recipe",
    ),
    "Nuts & Popcorn": (
        "Oven Baked", "Snacking", "Sharing", "Moreish", "Extra Crunchy", "Bar Style", "Pub Style",
        "Lightly Dusted",
    ),
    "Olive Oil": (
        "Cold Pressed", "First Pressed", "Single Estate", "Hand Harvested", "Early Harvest",
        "Unfiltered", "Stone Pressed", "Single Grove", "Late Harvest",
    ),
    "Oranges": _FRUIT,
    "Panettone": _FESTIVE,
    "Pasta": (
        "Bronze Cut", "Slow Dried", "Italian Style", "Al Dente", "Traditional", "Trattoria Style",
        "Quick Cook", "Hand Rolled",
    ),
    "Pickle": (
        "Extra Crunchy", "Tangy", "Chunky", "Traditional", "Small Batch", "Slow Brined",
        "Old Fashioned",
        "Barrel Aged",
    ),
    "Pizza": (
        "Wood Fired", "Thin & Crispy", "Deep Pan", "Hand Stretched", "Stonebaked", "Thin Crust",
        "Pan Baked", "Italian Style", "Pizzeria Style", "Oven Baked", "Fire Baked",
    ),
    "Porridge": (
        "Smooth Creamy", "Rolled", "Jumbo", "Slow Cooked", "Quick Cook", "Microwave Ready",
    ),
    "Potatoes": _VEGETABLE,
    "Ready Meal": (
        "Slow Cooked", "Restaurant Style", "Home Cooked Style", "Oven Baked", "Microwave Ready",
        "Family", "Home Style", "Hand Prepared", "Chef Prepared",
    ),
    "Rice & Grains": (
        "Fluffy", "Aged", "Quick Cook", "Steam Ready", "Microwave Ready", "Easy Cook", "Fragrant",
        "Stone Milled",
    ),
    "Sauce": (
        "Rich & Smooth", "Tangy", "Squeezy", "Signature Recipe", "Home Style",
        "Restaurant Style", "Silky", "Bold", "Family Recipe",
    ),
    "Seasoning": (
        "Hand Blended", "Bold", "Stoneground", "Freshly Ground", "Coarse Ground", "Home Style",
        "Butcher's Blend", "Small Batch",
    ),
    "Snack Bar": _BAR,
    "Spread": (
        "Stoneground", "Small Batch", "Slow Roasted", "Double Roasted", "Deep Roasted",
        "Extra Rich", "Home Style", "Velvety",
    ),
    "Sugar": (
        "Unrefined", "Fine", "Extra Fine", "Natural", "Free Flowing", "Slow Crystallized",
        "Baking", "Pure",
    ),
    "Sweets": (
        "Old Fashioned", "Hand Pulled", "Vintage Style", "Pick & Mix", "Sharing", "Traditional",
        "Nostalgic",
    ),
    "Tinned Food": (
        "Store Cupboard", "Cupboard Staple", "Home Style", "Signature Recipe", "Traditional",
        "Family",
    ),
    "Vinegar": (
        "Aged", "Barrel Aged", "Unfiltered", "Naturally Brewed", "Slow Fermented", "Traditional",
        "Small Batch", "Oak Aged",
    ),
    "Dip": (
        "Chunky", "Extra Creamy", "Thick & Creamy", "Sharing", "Home Style", "Small Batch",
        "Whipped",
    ),
    "Sandwich": (
        "Hand Cut", "Deep Filled", "Freshly Made", "Cafe Style", "Hand Prepared", "Chef Prepared",
    ),
    "Soup": (
        "Slow Cooked", "Home Style", "Farmhouse", "Velvety", "Small Batch", "Chef Prepared",
        "Kettle Cooked",
    ),
    "World Food": (
        "Street Style", "Restaurant Style", "Slow Cooked", "Home Style", "Fragrant",
        "Family Recipe", "Traditional", "Small Batch",
    ),
    "Yogurt": (
        "Greek Style", "Thick & Creamy", "Smooth & Creamy", "Rich & Creamy", "Extra Creamy",
        "Bio Live", "Strained", "Farmhouse", "Icelandic Style", "French Set", "Pot Set", "Luxury",
        "Swiss Style", "Whipped", "Lightly Set", "Indulgent",
    ),
    **SNACK_GAP_STYLES,
}  # fmt: skip
SUBS = tuple(dict.fromkeys(word for row in STYLES.values() for word in row))
NUMBERS = ()
#: The lead word alone is a model ("Finest Strawberry Jam"), the decoy-friendly short title.
BARE = True
#: The title leads with its brand in two of three draws (``line_grammar.brand_led``).
MIXED_BRAND = True
