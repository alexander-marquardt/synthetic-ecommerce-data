"""Marks and house styles of the eight invented large appliance brands (gen#334, #721) and Silver Chef (#1380).

Frostholm, Brimwell, Tavorne, Hollinmere, Cleavewick and Lunden & Voss sell the fridges,
dishwashers and laundry appliances of :mod:`large_appliance_rows`. Each draws its own name on its
product images: three lockups (the name beside, above or in a badge with the mark) and three marks
alone with a text tag, each with a mark no other brand uses. GoodLook and SingingSam (#721) also
sell the TVs of Electronics, and SingingSam its phones and a laptop. Silver Chef (#1380) sells the
stainless steel and silver-plated cookware, utensils and cutlery of :mod:`household_rows`, under a
chef's hat mark.

:mod:`house_styles` imports this module last, so the nine marks join ``MARKS`` and the nine styles
join ``HOUSE_STYLES`` whichever module is imported first.
"""

# ruff: noqa: E501 -- the style table reads best whole (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import house_styles as hs
from synthetic_ecommerce_data.domains.retail.house_styles import H, _dot, _ring, _stroke


def m_frost_star(c: str) -> list[str]:
    """Frost: a six-armed star of three crossing strokes."""
    return [
        _stroke("M0,-.85 L0,.85", 0.1, c),
        _stroke("M-.74,-.43 L.74,.43", 0.1, c),
        _stroke("M-.74,.43 L.74,-.43", 0.1, c),
        _dot(0, 0, 0.12, c),
    ]


def m_brim_bowl(c: str) -> list[str]:
    """A bowl filled to the brim: a half disc under a rim line."""
    return [
        f'<path d="M-.8,-.05 L.8,-.05 Q.8,.8 0,.8 Q-.8,.8 -.8,-.05 Z" fill="{c}"/>',
        _stroke("M-.9,-.3 L.9,-.3", 0.1, c),
    ]


def m_pennant(c: str) -> list[str]:
    """A pennant: a tall pole with a swallow-tail flag."""
    return [
        _stroke("M-.55,-.85 L-.55,.85", 0.12, c),
        f'<path d="M-.5,-.8 L.8,-.8 L.35,-.35 L.8,.1 L-.5,.1 Z" fill="{c}"/>',
    ]


def m_holly(c: str) -> list[str]:
    """Holly: a pointed leaf with two berries."""
    return [
        f'<path d="M-.8,.2 L-.45,-.3 L-.2,0 L.1,-.5 L.3,-.1 L.8,-.2 L.4,.3 L.1,.15 L-.15,.55 L-.4,.3 Z" fill="{c}"/>',
        _dot(-0.2, 0.75, 0.13, c),
        _dot(0.2, 0.75, 0.13, c),
    ]


def m_wick(c: str) -> list[str]:
    """A flame split by a wick: a teardrop with a line down its middle."""
    return [
        f'<path d="M0,-.9 Q.8,-.1 .55,.5 Q.3,.9 0,.9 Q-.3,.9 -.55,.5 Q-.8,-.1 0,-.9 Z" fill="{c}"/>',
        _stroke("M0,-.3 L0,.9", 0.09, "#ffffff"),
    ]


def m_double_slash(c: str) -> list[str]:
    """Two parallel slashes inside a ring."""
    return [
        _ring(0, 0, 0.82, 0.09, c),
        _stroke("M-.25,.5 L.15,-.5", 0.14, c),
        _stroke("M.1,.5 L.5,-.5", 0.14, c),
    ]


def m_lens_eye(c: str) -> list[str]:
    """An open eye: two lids and a pupil."""
    return [
        _stroke("M-.9,0 Q0,-.8 .9,0", 0.1, c),
        _stroke("M-.9,0 Q0,.8 .9,0", 0.1, c),
        _dot(0, 0, 0.24, c),
    ]


def m_note_pair(c: str) -> list[str]:
    """A beamed pair of musical notes."""
    return [
        _dot(-0.5, 0.6, 0.22, c),
        _dot(0.45, 0.45, 0.22, c),
        _stroke("M-.3,.6 L-.3,-.6 L.65,-.75 L.65,.45", 0.11, c, "miter"),
    ]


def m_toque(c: str) -> list[str]:
    """A chef's hat: three puffs over a band, a gap between them."""
    return [
        _dot(-0.45, -0.25, 0.33, c),
        _dot(0, -0.5, 0.4, c),
        _dot(0.45, -0.25, 0.33, c),
        f'<rect x="-.55" y="-.2" width="1.1" height=".6" fill="{c}"/>',
        _stroke("M-.55,.68 L.55,.68", 0.14, c),
    ]


hs.MARKS.update(
    {
        "toque": m_toque,
        "frost_star": m_frost_star,
        "brim_bowl": m_brim_bowl,
        "pennant": m_pennant,
        "holly": m_holly,
        "wick": m_wick,
        "double_slash": m_double_slash,
        "lens_eye": m_lens_eye,
        "note_pair": m_note_pair,
    }
)

# fmt: off
#: Brand -> house style: six lockups (the wordmark is the brand field), three marks with a tag.
STYLES = {
    "Frostholm":      H("thin",    "#2f6f9a", "#17364d", 1.0,  False, "sharp", "frost_star",   "mark_left",  "top_left",      "none",      "sans",     700, "caps",      3.5),
    "Brimwell":       H("rounded", "#a2562f", "#43251a", 1.1,  False, "round", "brim_bowl",    "mark_only",  "bottom_left",   "rect",      "humanist", 400, "title",     0.5),
    "Tavorne":        H("double",  "#5b7f3a", "#26331a", 0.95, True,  "sharp", "pennant",      "mark_only",  "top_right",     "flag",      "serif",    700, "smallcaps", 2.5),
    "Hollinmere":     H("heavy",   "#6a3f8c", "#2c1a3e", 1.05, False, "round", "holly",        "mark_above", "bottom_right",  "none",      "serif",    400, "title",     0.5),
    "Cleavewick":     H("none",    "#c27a1c", "#4b2d0b", 0.9,  False, "sharp", "wick",         "mark_only",  "bottom_right",  "underline", "mono",     400, "lower",     3.5),
    "Lunden & Voss":  H("ticks",   "#3b4a5a", "#161c24", 1.2,  False, "round", "double_slash", "badge",      "top_center",    "none",      "sans",     400, "smallcaps", 4.0, True),
    "GoodLook":       H("thin",    "#b33a3a", "#431616", 1.0,  False, "round", "lens_eye",     "mark_left",  "top_left",      "none",      "serif",    700, "title",     1.3, True),
    "SingingSam":     H("double",  "#0f7c85", "#0a3034", 1.15, False, "round", "note_pair",    "band_bottom", "bottom_center", "none",     "humanist", 400, "caps",      2.0),
    "Silver Chef":    H("thin",    "#6c7a86", "#222a31", 1.25, True,  "round", "toque",        "mark_above", "top_center",    "none",      "serif",    700, "caps",      1.5),
}
# fmt: on
hs.HOUSE_STYLES.update(STYLES)
