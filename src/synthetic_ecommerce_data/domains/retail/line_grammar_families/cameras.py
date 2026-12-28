"""The cameras family of the line grammar: cameras, lenses and camera accessories (gen#1450).

A model is a plain word of the family, an optional sub-model and a number, then the
descriptors and the kind. The lead words are plain English words, not coined brand-sounding
ones, names or places.
"""

from __future__ import annotations

#: The product types of the family.
KINDS = ("Camera", "Camera Lens", "Camera Accessory")
#: The lead word of a model.
LEADS = (
    "Aperture", "Exposure", "Panorama", "Snapshot", "Tableau", "Montage", "Darkroom",
    "Silhouette", "Candid", "Contrast", "Filmstrip", "Sequence", "Vista", "Diorama", "Newsreel",
    "Postcard", "Emulsion", "Outtake", "Storyboard", "Cutaway",
)  # fmt: skip
#: The sub-model word that may follow the lead.
SUBS = ("Mini", "Plus", "Max", "Duo", "Lite", "Pro")
#: The numbers a model may carry.
NUMBERS = (2, 3, 4, 5, 6, 7, 8, 9)
