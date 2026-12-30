"""The drink family of the line grammar: tea, coffee, juice and the soft drinks (gen#665,
gen#513).

The model shape is the pantry's (see :mod:`line_grammar_families.pantry`): a plain lead word and
an optional style word of the kind, then the product, e.g. "Brisk Whole Leaf Tea".
"""

from __future__ import annotations

KINDS = (
    "Tea", "Coffee", "Coffee Pods", "Juice", "Soft Drink", "Milk", "Plant Milk", "Hot Chocolate",
    "Ginger Beer", "Root Beer", "Bottled Water", "Iced Tea", "Energy Drink", "Kombucha",
    "Flavored Milk",
)  # fmt: skip
#: The lead words of the scale build.
LEADS = (
    "Elevenses", "Teatime", "Poolside", "Winter", "Autumn", "Perky", "Breezy", "Vivid",
)  # fmt: skip
#: The lead words of the grocery build: disjoint from ``LEADS`` (gen#642).
GROCERY_LEADS = (
    "Brisk", "Lively", "Evening", "Crisp", "Zesty", "Refresh", "Vital", "Balanced",
    "Lunchtime", "Cheery", "Cheerful", "Fizz", "Bubbly", "Quench",
)  # fmt: skip
_FIZZY = (
    "Sparkling", "Lightly Sparkling", "Traditional", "Old Fashioned", "Extra Fizzy", "Craft Made",
    "Signature Recipe", "Refreshing", "Homely", "Small Batch", "Botanical", "Hand Crafted",
)  # fmt: skip
#: Kind -> the style words a model of it may carry after its lead word: see the pantry's.
STYLES = {
    "Tea": (
        "Extra Strong", "Afternoon", "Mellow Blend", "Signature Blend", "Full Bodied",
        "Well Rounded", "Hand Picked", "High Grown", "Smooth Blend", "Rich Blend", "Everyday Blend",
    ),
    "Coffee": (
        "Freshly Roasted", "Slow Roasted", "Small Batch", "Smooth Blend", "Rich Blend",
        "Barista Style", "Hand Roasted", "Roastery Style",
    ),
    "Coffee Pods": (
        "Freshly Roasted", "Slow Roasted", "Small Batch", "Barista Style", "Hand Roasted",
        "Roastery Style", "Machine Ready", "Single Serve",
    ),
    "Juice": (
        "Breakfast", "Sun Ripened", "Refreshing", "Daily Pour", "Lunchbox", "Family", "Sharing",
        "Thirst Quenching",
    ),
    "Soft Drink": _FIZZY,
    "Milk": (
        "Filtered", "Farm Fresh", "Single Herd", "Grass Fed", "Family Farm", "Extra Fresh",
        "Everyday Fresh", "Pasture Raised",
    ),
    "Plant Milk": (
        "Creamy", "Extra Creamy", "Silky", "Toasted", "Everyday Blend", "Frothy", "Silky Smooth",
    ),
    "Hot Chocolate": (
        "Luxury", "Rich", "Velvety", "Indulgent", "Extra Rich", "Instant", "Belgian Style",
        "Cafe Style", "Creamy",
    ),
    "Ginger Beer": _FIZZY,
    "Root Beer": _FIZZY,
    "Bottled Water": (
        "Pure", "Hillside", "Clean Tasting", "Refreshing", "Thirst Quenching", "Naturally Filtered",
        "Family", "Lunchbox",
    ),
    "Iced Tea": (
        "Slow Brewed", "Cold Brewed", "Home Style", "Refreshing", "Lightly Sweet", "Small Batch",
        "Thirst Quenching",
    ),
    "Energy Drink": (
        "Extra Strength", "Quick Lift", "Long Shift", "Full Throttle", "Ice Cold", "Refreshing",
    ),
    "Kombucha": (
        "Slow Fermented", "Small Batch", "Naturally Brewed", "Traditional", "Craft Made",
        "Botanical", "Unfiltered",
    ),
    "Flavored Milk": (
        "Creamy", "Extra Creamy", "Thick & Creamy", "Silky", "Frothy", "Cafe Style", "Farm Fresh",
    ),
}  # fmt: skip
SUBS = tuple(dict.fromkeys(word for row in STYLES.values() for word in row))
NUMBERS = ()
#: The lead word alone is a model, the decoy-friendly short title.
BARE = True
#: The title leads with its brand in two of three draws (``line_grammar.brand_led``).
MIXED_BRAND = True
