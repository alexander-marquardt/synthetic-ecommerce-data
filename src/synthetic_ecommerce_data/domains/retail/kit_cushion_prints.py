"""What a printed cushion has printed on it, from the words of its title (gen#1418).

Each picture of :data:`PICTURES` is a few flat shapes in a box 100 units square, as a screen print
is, each in one ink. On a dark cloth it is printed on a pale disc, so it shows. :func:`printed`
puts one on the cushion, or the words the record says are printed there, or a pattern that covers
the whole cloth.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import _path, _tint, _word
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit

K, G, R, Y, W, B, N, S = "#3a3f45", "#4c7a46", "#b8432f", "#d9a23a", "#f5f1e6", "#3c6a94", "#8a5f3a", "#9aa4ab"

Shape = tuple[str, str]  # an outline, and the ink that fills it ("-K" strokes it in K)


def _disc(x: float, y: float, r: float) -> str:
    k = r * 0.5523
    return f"M{x - r:g},{y:g} C{x - r:g},{y - k:g} {x - k:g},{y - r:g} {x:g},{y - r:g} C{x + k:g},{y - r:g} {x + r:g},{y - k:g} {x + r:g},{y:g} C{x + r:g},{y + k:g} {x + k:g},{y + r:g} {x:g},{y + r:g} C{x - k:g},{y + r:g} {x - r:g},{y + k:g} {x - r:g},{y:g} Z"


_LAWN = [("M2,84 L98,84 L98,96 L2,96 Z", G), ("M14,84 L26,84 L22,96 L8,96 Z M42,84 L54,84 L54,96 L40,96 Z M70,84 L82,84 L88,96 L74,96 Z", "#7ba466")]
_FLAME = ("M50,40 Q58,28 50,16 Q70,26 66,42 Z M36,42 Q42,32 36,22 Q50,32 48,42 Z", Y)

#: The word of a title -> what is printed for it, back to front.
PICTURES: dict[str, list[Shape]] = {
    "Robot Mower": [*_LAWN, ("M14,78 Q16,50 44,48 Q82,48 88,70 L88,80 L14,80 Z", K), ("M30,62 Q34,54 46,54 L66,56 Q58,64 30,64 Z", G), (_disc(30, 78, 10), S), (_disc(78, 79, 7), S)],
    "Lawn Mower": [*_LAWN, ("M62,64 L92,14 M84,12 L97,17", "-N"), ("M26,64 L70,64 L62,50 L34,50 Z", R), (_disc(32, 72, 15), K), (_disc(32, 72, 8), S), (_disc(64, 75, 11), K), (_disc(64, 75, 5), S)],
    "Hose": [*_LAWN, (_disc(48, 48, 35), "-G"), (_disc(48, 48, 25), "-G"), (_disc(48, 48, 15), "-G"), ("M70,76 Q92,76 88,50 L88,32", "-G"), ("M83,14 L93,14 L91,34 L85,34 Z", Y)],
    "Hedge Trimmer": [("M4,56 Q4,44 18,46 Q24,36 36,44 Q48,36 58,46 Q74,38 80,48 Q96,46 96,58 L96,96 L4,96 Z", G), ("M30,26 L98,8 L99,14 L32,34 Z", S), ("M38,24 l3,-6 l3,5 M52,20 l3,-6 l3,5 M66,16 l3,-6 l3,5 M80,12 l3,-6 l3,5", "-K"), ("M6,24 L30,18 L36,34 L14,42 Q2,40 6,24 Z", R)],
    "Trimmer": [*_LAWN, ("M20,12 L70,76", "-K"), ("M10,10 L24,4 L32,18 L18,24 Z", R), ("M34,34 L50,22", "-R"), ("M58,76 Q70,60 88,76 Z", R), ("M84,80 l10,3 M84,82 l8,6", "-K")],
    "Furniture Set": [*_LAWN, ("M26,50 L74,50 L74,56 L26,56 Z M30,56 L35,56 L33,84 L28,84 Z M65,56 L70,56 L72,84 L67,84 Z", N), ("M6,28 L13,28 L15,60 L24,60 L24,84 L19,84 L19,66 L12,66 L12,84 L7,84 Z M94,28 L87,28 L85,60 L76,60 L76,84 L81,84 L81,66 L88,66 L88,84 L93,84 Z", K), ("M46,34 L54,34 L52,50 L48,50 Z", B), (_disc(50, 30, 6), R)],
    "Garden Table": [("M6,10 L94,10 L94,17 L6,17 Z M12,17 L18,17 L18,92 L12,92 Z M82,17 L88,17 L88,92 L82,92 Z", N), ("M8,8 Q16,0 24,8 Q34,0 42,8 Q52,0 60,8 Q70,0 78,8 Q88,0 94,10 L6,10 Z M18,18 Q28,24 22,36 Q16,30 18,18 Z", G), ("M24,58 L76,58 L80,70 L20,70 Z", W), ("M28,70 L33,70 L31,92 L26,92 Z M67,70 L72,70 L74,92 L69,92 Z", N), ("M34,50 L44,50 L42,58 L36,58 Z", R), ("M56,46 L62,46 L63,58 L55,58 Z", B)],
    "Parasol": [("M47,14 L52,14 L52,92 L47,92 Z", N), ("M4,46 Q12,10 50,10 Q88,10 96,46 Z", R), ("M20,46 Q24,20 50,10 Q40,26 38,46 Z M62,46 Q60,26 50,10 Q76,20 80,46 Z", W), ("M58,66 L88,92 M62,92 L90,64", "-N"), ("M60,66 Q74,84 90,66 L86,62 Q74,76 64,64 Z", B)],
    "Planter": [("M8,58 L34,58 L31,86 L11,86 Z M37,58 L63,58 L60,86 L40,86 Z M66,58 L92,58 L89,86 L69,86 Z", "#b9673c"), ("M21,58 Q4,44 14,26 Q20,36 21,48 Q24,30 34,26 Q34,46 21,58 Z M50,58 Q38,42 42,20 Q50,28 50,42 Q56,26 62,24 Q62,46 50,58 Z M79,58 Q62,48 68,30 Q77,38 79,48 Q82,28 92,30 Q92,50 79,58 Z", G), ("M2,86 L98,86 L98,93 L2,93 Z", N)],
    "Outdoor Light": [(_disc(50, 50, 46), "#f6dc8c"), ("M38,18 Q50,2 62,18", "-K"), ("M26,26 L50,12 L74,26 Z M30,80 L70,80 L74,90 L26,90 Z", K), ("M31,28 L69,28 L66,78 L34,78 Z", W), ("M50,36 Q62,54 50,68 Q38,54 50,36 Z", Y), ("M31,28 L34,78 M69,28 L66,78 M50,26 L50,34", "-K")],
    "Hand Tool": [("M30,40 L70,40 L70,94 L30,94 Z", W), (_disc(50, 62, 9), R), ("M36,80 L64,80 M40,87 L60,87", "-G"), ("M8,6 L14,2 L60,62 L52,68 Z", N), ("M50,64 L64,56 Q84,76 82,92 Q62,90 50,64 Z", S), ("M92,6 L86,2 L42,60 L50,66 Z", N), ("M46,58 L26,76 L18,90 M48,62 L32,80 L26,94 M42,54 L20,70 L10,84", "-S")],
    "Watering Can": [("M30,40 L72,40 L76,88 L26,88 Z", B), ("M70,48 Q98,44 92,66 Q88,78 75,76 M38,40 Q50,12 66,40", "-B"), ("M28,74 L6,36 L12,33 L31,56 Z M0,38 L16,28 L18,34 L3,44 Z", B), ("M4,48 l-3,8 M9,46 l-2,10 M14,43 l0,10", "-S"), (_disc(52, 64, 8), R), (_disc(52, 64, 3), Y)],
    "Bird Feeder": [("M50,0 L50,16", "-K"), ("M24,30 L50,12 L76,30 Z M28,78 L72,78 L72,85 L28,85 Z", G), ("M36,30 L64,30 L64,78 L36,78 Z", "#e9d9ae"), (_disc(50, 62, 5), K), ("M12,64 Q12,50 24,50 Q32,40 38,50 L44,52 L38,56 Q36,72 20,72 L4,78 Z", N), ("M26,58 Q36,56 34,66 Q28,72 24,66 Z", R), (_disc(33, 50, 1.8), K)],
    "Grill Accessory": [("M4,10 L96,10 L96,15 L4,15 Z", K), ("M18,15 L24,15 L23,58 L19,58 Z M12,58 L30,58 L32,90 L10,90 Z", S), ("M44,15 L48,80 M58,15 L54,80", "-S"), ("M44,78 L50,92 L58,78 Z", S), ("M76,15 L82,15 L82,58 L76,58 Z", N), ("M68,58 L90,58 L90,70 L68,70 Z", N), ("M70,70 l0,14 M75,70 l0,14 M80,70 l0,14 M85,70 l0,14 M89,70 l0,14", "-K")],
    "BBQ": [("M2,6 Q50,24 98,6", "-K"), (_disc(20, 16, 4), Y), (_disc(50, 20, 4), R), (_disc(80, 16, 4), Y), _FLAME, ("M18,44 L82,44 Q80,72 50,72 Q20,72 18,44 Z", K), ("M36,68 L26,96 M64,68 L74,96 M31,84 L69,84", "-K"), ("M14,42 L86,42 L86,46 L14,46 Z", S)],
    "Storage Print": [*_LAWN, ("M12,40 L56,40 L56,86 L12,86 Z", N), ("M6,42 L34,14 L62,42 Z", R), ("M27,54 L42,54 L42,86 L27,86 Z", W), ("M62,62 L94,62 L94,86 L62,86 Z", G), ("M60,55 L96,55 L96,63 L60,63 Z", K), (_disc(8, 82, 5), R), (_disc(60, 85, 4), R)],
    "Grandfather Clock": [("M30,14 Q50,-4 70,14 L70,94 L30,94 Z", N), (_disc(50, 28, 15), W), ("M50,18 L50,28 L57,32", "-K"), ("M40,50 L60,50 L60,84 L40,84 Z", W), ("M50,50 L50,72", "-K"), (_disc(50, 74, 6), Y), ("M26,92 L74,92 L74,99 L26,99 Z", K)],
    "Diary": [("M18,4 L82,4 L82,96 L18,96 Z", "#5b2f23"), ("M78,8 L86,8 L86,92 L78,92 Z", W), ("M26,12 L74,12 L74,88 L26,88 Z", "-Y"), ("M36,28 L64,28 L64,44 L36,44 Z", W), ("M40,36 L60,36", "-K"), ("M76,48 L92,48 L92,60 L76,60 Z", Y)],
    "Snow Trousers": [("M26,4 L74,4 L82,94 L56,94 L50,40 L44,94 L18,94 Z", R), ("M26,4 L74,4 L75,14 L25,14 Z M19,80 L45,80 L44,94 L18,94 Z M55,80 L81,80 L82,94 L56,94 Z", K), ("M32,14 L30,36 M68,14 L70,36", "-W")],
    "Bike Saddle": [("M4,36 Q10,18 34,22 Q66,30 96,32 Q100,42 88,44 Q60,46 44,58 Q24,68 10,58 Q2,48 4,36 Z", N), ("M14,34 Q40,30 86,37", "-Y"), ("M22,60 Q44,78 78,44 M46,62 L46,70", "-K"), ("M40,68 L52,68 L56,98 L44,98 Z", S)],
    "Kayak": [("M0,80 Q12,72 24,80 Q36,88 48,80 Q60,72 72,80 Q84,88 100,80 L100,94 L0,94 Z", B), ("M2,58 Q50,70 98,58 Q84,82 50,82 Q16,82 2,58 Z", R), ("M36,66 Q50,60 64,66 Q50,72 36,66 Z", K), ("M12,14 L88,56", "-N"), ("M4,4 L18,10 L20,20 L10,18 Z M96,66 L82,60 L80,50 L90,52 Z", Y)],
    "Fishing Rod": [("M8,96 L80,8", "-N"), ("M5,92 L18,76 L24,81 L11,99 Z", K), (_disc(30, 78, 8), S), ("M80,8 Q92,30 84,62", "-K"), ("M62,76 Q78,60 92,74 L100,66 L99,86 L91,78 Q76,90 62,76 Z", B), (_disc(70, 74, 2), W)],
    "Exercise Bike": [("M14,92 L46,92 L46,97 L14,97 Z M58,92 L90,92 L90,97 L58,97 Z", K), (_disc(70, 72, 20), "-K"), (_disc(70, 72, 11), S), ("M34,94 L46,62 L70,72 M46,62 L38,26 M46,62 L76,20 M70,72 L76,94 L70,72 L72,40", "-R"), ("M24,22 L50,22 L48,30 L28,30 Z", K), ("M68,14 L90,12 L90,18 L68,22 Z", K)],
    "Pickleball": [("M28,8 Q50,-4 72,8 Q80,34 62,60 L38,60 Q20,34 28,8 Z", B), ("M34,14 Q50,6 66,14", "-W"), ("M42,60 L58,60 L57,94 L43,94 Z", K), ("M42,68 L58,64 M42,78 L58,74 M43,88 L57,84", "-S"), (_disc(82, 74, 14), Y), *((_disc(x, y, 2.2), K) for x, y in ((78, 68), (87, 69), (82, 76), (75, 78), (89, 79)))],
    "Cooler": [("M12,40 L88,40 L84,90 L16,90 Z", B), ("M8,28 L92,28 L92,41 L8,41 Z", W), ("M28,28 Q28,8 50,8 Q72,8 72,28", "-K"), ("M14,56 L86,56 L85,66 L15,66 Z", W), ("M44,38 L56,38 L56,48 L44,48 Z", K)],
    "Bike Lock": [("M30,50 L30,28 Q30,6 50,6 Q70,6 70,28 L70,50", "-S"), ("M18,48 L82,48 L82,94 L18,94 Z", Y), (_disc(50, 66, 7), K), ("M47,68 L53,68 L55,84 L45,84 Z", K)],
    "Snowboard": [("M24,16 Q24,-2 38,0 Q52,4 54,20 L78,80 Q82,98 66,100 Q52,98 46,82 Z", B), ("M29,20 L52,14 L58,30 L34,38 Z M42,62 L66,52 L72,68 L47,77 Z", Y), ("M32,30 L54,22 M46,70 L70,60", "-K"), ("M82,10 L82,30 M73,15 L91,25 M73,25 L91,15", "-S")],
    "Sleeping Cat": [("M10,62 Q10,30 48,28 Q90,28 92,62 Q92,86 50,86 Q12,86 10,62 Z", "#6d6a70"), ("M8,54 L12,36 L24,44 L36,44 L46,35 L50,54 Q50,74 29,74 Q8,74 8,54 Z", "#87848b"), ("M15,56 Q20,61 25,56 M33,56 Q38,61 43,56 M29,62 L29,66", "-K"), ("M90,66 Q84,92 46,84 Q34,82 32,78 Q56,82 72,70 Z", "#504e54"), ("M62,22 L72,22 L62,32 L72,32 M78,8 L90,8 L78,20 L90,20", "-K")],
    "Baseball": [(_disc(50, 50, 40), W), (_disc(50, 50, 40), "-K"), ("M22,22 Q46,50 22,78 M78,22 Q54,50 78,78", "-R"), ("M26,36 l9,-4 M32,46 l9,-2 M32,56 l9,2 M26,66 l9,4 M74,36 l-9,-4 M68,46 l-9,-2 M68,56 l-9,2 M74,66 l-9,4", "-R")],
    "Face": [("M58,4 Q24,8 30,40 Q32,48 24,56 Q30,60 31,64 Q28,70 34,74 Q32,86 52,84 Q56,92 54,98 M40,36 Q50,28 60,36 M42,42 Q50,48 58,42 Q50,38 42,42 M66,30 Q76,40 72,58 M58,4 Q88,10 84,46 Q80,66 78,98 M34,68 Q42,66 46,70", "-K")],
    "Basketball": [("M50,5 L50,95 M5,50 L95,50 M18,18 Q46,50 18,82 M82,18 Q54,50 82,82", "-K")],
}  # fmt: skip
#: The pictures printed straight on the cloth, whatever its color.
BARE = frozenset({"Basketball"})
_INKS = {"K": K, "G": G, "R": R, "Y": Y, "W": W, "B": B, "N": N, "S": S}


def _leaves(base: str) -> list[str]:
    """Rows of a leafy sprig, as a wallpaper repeats it."""
    out = []
    for row, y in enumerate(range(92, 340, 46)):
        for x in range(92 + 27 * (row % 2), 314, 54):
            leaf = f"M{x},{y} Q{x - 22},{y - 6} {x - 20},{y - 26} Q{x - 2},{y - 20} {x},{y} Q{x + 2},{y - 20} {x + 20},{y - 26} Q{x + 22},{y - 6} {x},{y} Z"
            stem = f"M{x},{y + 14} L{x},{y - 18}"
            out += [_path(leaf, _tint(base, 0.5), 1), _path(stem, "none", 2, "", _tint(base, 0.7))]
    return out


def _dimples(center: tuple[float, float]) -> list[str]:
    """A golf ball's dimples, in rows across a round cushion, each shaded above and lit below."""
    out = []
    for row in range(-9, 10):
        for col in range(-9, 10):
            x, y = (col + 0.5 * (row % 2)) * 17.5, row * 15.5
            if x * x + y * y < 148 * 148:
                spot = _disc(center[0] + x, center[1] + y, 6)
                out += [_dim(spot, 0.16), f'<g transform="translate(1 1.6)">{_lit(_disc(center[0] + x, center[1] + y, 4.4), 0.3)}</g>']
    return out


def printed(motif: str, words: str, base: str, center: tuple[float, float], size: float, bands: list[str]) -> list[str]:
    """What the cloth has printed on it, as one group; nothing for a plain cushion. ``bands`` are
    the lines across the cushion and down it that a check is woven on."""
    if motif == "check":
        across = "".join(_path(d, "none", 24, ' class="check" stroke-opacity=".5"', "#fbf7ee") for d in bands)
        return [across]
    if motif == "leaves":
        return ['<g class="print">', *_leaves(base), "</g>"]
    if motif == "Golf Ball":
        return ['<g class="print">', *_dimples(center), "</g>"]
    if words:
        lines = words.upper().split()
        top = center[1] - 25 * (len(lines) - 1)
        text = [_word(line, center[0], top + 50 * i, 210, 44) for i, line in enumerate(lines)]
        rules = [_path(f"M110,{y:g} L290,{y:g}", "none", 3, "", R) for y in (top - 42, top + 50 * len(lines) - 8)]
        return ['<g class="print">', *rules, *text, "</g>"]
    if not motif:
        return []
    dark = sum(int(base[i : i + 2], 16) for i in (1, 3, 5)) < 560
    disc = [_path(_disc(50, 50, 68), _tint(base, 0.82), 1.4)] if dark and motif not in BARE else []
    k = (1.72 if disc else 1.9) * size
    marks = [
        _path(d, "none", 4.2, "", _INKS[ink[1]]) if ink[0] == "-" else _path(d, ink, 0.9, ' fill-opacity=".92"')
        for d, ink in PICTURES[motif]
    ]
    move = f"translate({center[0] - 50 * k:g} {center[1] - 50 * k:g}) scale({k:g})"
    return [f'<g class="print" transform="{move}">', *disc, *marks, "</g>"]
