"""The costumes family of the line grammar: costumes, masks and novelty pieces (gen#1450).

A model is a plain word of the family, an optional sub-model and a number, then the
descriptors and the kind. The lead words are plain English words, not coined brand-sounding
ones, names or places.
"""

from __future__ import annotations

#: The product types of the family.
KINDS = ("Costume", "Costume Mask", "Costume Accessory")
#: The lead word of a model.
LEADS = (
    "Disguise", "Charade", "Pageant", "Parade", "Revelry", "Encore", "Curtain", "Spotlight",
    "Pantomime", "Rehearsal", "Jester", "Daydream", "Legend", "Mischief", "Antic", "Jest", "Prank",
    "Frisk", "Caprice", "Fancy", "Swagger", "Ruse",
)  # fmt: skip
#: The sub-model word that may follow the lead.
SUBS = ("Mini", "Plus", "Max", "Duo", "Lite", "Pro")
#: The numbers a model may carry.
NUMBERS = (2, 3, 4, 5, 6, 7, 8, 9)
