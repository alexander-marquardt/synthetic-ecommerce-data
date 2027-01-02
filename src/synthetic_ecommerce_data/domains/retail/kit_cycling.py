"""Cycling accessory shapes for the retail drawing kit (gen#625).

The accessories a shopper finds next to the bikes on a search for ``bicycle`` or ``bike``: each
is drawn as what it is, so a saddle or a pair of pedals never reads as a bike. Outlines are the
kit's ink, and the record's fill (color and pattern) paints the main surface.

===============  =============================================  ==========================
shape            draws                                          params
===============  =============================================  ==========================
chain_lube       a squeeze bottle with a drip nozzle, or a      style (drip, spray)
                 spray can with its straw
bike_bottle      a sports bottle with a push-pull valve and a   style (squeeze, insulated)
                 waist grip, or with an insulated double wall
bike_saddle      a saddle seen from above: long and narrow on   style (road, comfort)
                 the slant, or wide and padded
bike_pedals      a pair of pedals: flat platforms with pins,    style (flat, clipless)
                 or clipless bodies with their cleat springs
===============  =============================================  ==========================

Each is drawn across the product area, lit from the upper left by one gradient over the record's
fill (``kit_textured._light``), with a ground shadow, so it fills at least half of the product
area, textured (gen#1202, ``tests/test_sports_fill_1202.py``).

A drawing never prints a volume or a size: a style's SKUs share one image per colorway. Every
param is a string with a default, so each shape also draws bare.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_sports import POLE, _ell, _label, _rect
from synthetic_ecommerce_data.domains.retail.kit_textured import _light, _shaded

#: The gradient every cycling drawing is lit by.
LIGHT = "cycling-light"


def chain_lube(paint: str, fill: Fill, label: str | None, style: str = "drip") -> list[str]:
    """Chain lube: a ``drip`` squeeze bottle with a long nozzle, or a ``spray`` can and straw."""
    dark = _shade(fill.base, 0.35)
    band = _tint(fill.base, 0.55)
    if style.lower() == "spray":
        return _label([
            _light(LIGHT),
            _shadow(200, 362, 120),
            *_shaded("M88,120 Q90,80 200,70 Q310,80 312,120 Z", paint, LIGHT),
            *_shaded("M88,120 L312,120 L312,346 Q312,362 296,362 L104,362 Q88,362 88,346 Z", paint, LIGHT),
            *_shaded("M160,72 L160,52 Q160,44 168,44 L232,44 Q240,44 240,52 L240,72 Z", POLE, LIGHT),
            _rect(176, 30, 48, 18, dark, 5),
            _line("M224,38 L330,30", 4),
            _rect(88, 190, 224, 110, band, 0, LW_DETAIL),
            _path("M88,236 Q200,212 312,236 L312,256 Q200,232 88,256 Z", dark, LW_DETAIL),
            _line("M90,130 L310,130", LW_DETAIL),
            _highlight("M110,136 L110,344", 10, 0.45),
        ], label)
    return _label([
        _light(LIGHT),
        _shadow(200, 362, 122),
        *_shaded("M84,346 L84,170 Q84,116 148,104 L252,104 Q316,116 316,170 L316,346 Q316,362 300,362 L100,362 Q84,362 84,346 Z", paint, LIGHT),
        *_shaded("M150,106 Q156,80 176,74 L224,74 Q244,80 250,106 Z", dark, LIGHT),
        *_shaded("M184,76 L190,30 L210,30 L216,76 Z", POLE, LIGHT),
        _rect(92, 196, 216, 120, band, 0, LW_DETAIL),
        _path("M92,280 Q150,250 200,276 Q250,302 308,272 L308,296 Q250,326 200,300 Q150,274 92,304 Z", dark, LW_DETAIL),
        _ell(200, 234, 22, 26, dark, LW_DETAIL),
        _highlight("M104,180 L104,344", 10, 0.45),
    ], label)


def bike_bottle(paint: str, fill: Fill, label: str | None, style: str = "squeeze") -> list[str]:
    """A bike bottle: a ``squeeze`` bottle with a waist grip, or an ``insulated`` straight wall."""
    dark = _shade(fill.base, 0.35)
    if style.lower() == "insulated":
        body = "M92,346 L92,140 Q92,104 140,98 L260,98 Q308,104 308,140 L308,346 Q308,362 292,362 L108,362 Q92,362 92,346 Z"
        wall = [
            _path("M92,150 L308,150 L308,170 L92,170 Z", _tint(fill.base, 0.5), LW_DETAIL),
            _path("M92,318 L308,318 L308,338 L92,338 Z", _tint(fill.base, 0.5), LW_DETAIL),
            # the foil of the double wall, seen as a soft sheen down the bottle
            _path("M232,176 L268,176 L268,312 L232,312 Z", "#ffffff", 0, ' fill-opacity=".18"'),
        ]
    else:
        body = "M90,346 L90,266 Q108,236 90,206 L90,140 Q90,104 140,98 L260,98 Q310,104 310,140 L310,206 Q292,236 310,266 L310,346 Q310,362 294,362 L106,362 Q90,362 90,346 Z"
        # the soft grip ribs below the waist
        wall = [_line(" ".join(f"M{x},292 L{x},332" for x in range(122, 290, 24)), 2.4, ' stroke-opacity=".55"', dark)]
        wall += [_line("M98,206 Q200,226 302,206", 3), _line("M98,266 Q200,246 302,266", 3)]
    return _label([
        _light(LIGHT),
        _shadow(200, 362, 118),
        *_shaded(body, paint, LIGHT),
        *wall,
        *_shaded("M138,100 L138,66 Q138,58 146,58 L254,58 Q262,58 262,66 L262,100 Z", dark, LIGHT),
        _line(" ".join(f"M{x},62 L{x},96" for x in range(150, 256, 12)), 1.6, ' stroke-opacity=".5"'),
        *_shaded("M174,58 L176,36 Q178,30 186,30 L214,30 Q222,30 224,36 L226,58 Z", POLE, LIGHT),
        _highlight("M116,150 L116,340", 10, 0.45),
    ], label)


def bike_saddle(paint: str, fill: Fill, label: str | None, style: str = "road") -> list[str]:
    """A saddle from above: ``road`` (long and narrow, on the slant, with its relief channel) or
    ``comfort`` (wide and deeply padded, nose up)."""
    dark = _shade(fill.base, 0.4)
    if style.lower() == "comfort":
        top = "M164,40 Q200,30 236,40 Q250,90 262,150 Q350,180 360,260 Q360,346 200,354 Q40,346 40,260 Q50,180 138,150 Q150,90 164,40 Z"
        side = "M40,260 Q40,346 200,354 Q360,346 360,260 L360,284 Q356,362 200,362 Q44,362 40,284 Z"
        seams = [
            _line("M170,56 Q156,150 112,200 Q70,250 82,318", 2.2, ' stroke-dasharray="6 5"', dark),
            _line("M230,56 Q244,150 288,200 Q330,250 318,318", 2.2, ' stroke-dasharray="6 5"', dark),
            _path("M200,170 Q236,200 236,260 Q220,300 200,302 Q180,300 164,260 Q164,200 200,170 Z", _shade(fill.base, 0.18), LW_DETAIL),
        ]
        return _label([
            _light(LIGHT),
            _shadow(200, 362, 160),
            *_shaded(side, dark, LIGHT),
            *_shaded(top, paint, LIGHT),
            *seams,
            _highlight("M150,90 Q120,190 70,250", 9, 0.4),
        ], label)
    # a road saddle is about twice as long as it is wide: it is drawn nose up, its wide back
    # on the shell that shows under the padding
    top = "M178,30 Q200,24 222,30 L234,120 Q248,186 300,226 Q334,258 324,318 Q306,354 200,356 Q94,354 76,318 Q66,258 100,226 Q152,186 166,120 Z"
    shell = "M76,318 Q94,354 200,356 Q306,354 324,318 L322,336 Q304,362 200,362 Q96,362 78,336 Z"
    channel = "M200,92 Q214,160 222,230 Q224,290 200,316 Q176,290 178,230 Q186,160 200,92 Z"
    return _label([
        _light(LIGHT),
        _shadow(200, 362, 130),
        *_shaded(shell, dark, LIGHT),
        *_shaded(top, paint, LIGHT),
        _path(channel, dark, LW_DETAIL),
        _line("M186,44 L172,124 Q160,196 110,238 Q80,266 88,316", 2.2, ' stroke-dasharray="6 5"', dark),
        _line("M214,44 L228,124 Q240,196 290,238 Q320,266 312,316", 2.2, ' stroke-dasharray="6 5"', dark),
        _highlight("M184,50 L174,130 Q164,190 120,230", 8, 0.45),
    ], label)


def _flat_pedal(x: float, y: float, paint: str, dark: str) -> list[str]:
    """One platform pedal from above, its corner at (``x``, ``y``): a body with a window and
    traction pins, on its spindle."""
    out = [
        *_shaded(f"M{x + 20},{y} L{x + 172},{y} Q{x + 192},{y} {x + 192},{y + 20} L{x + 192},{y + 168} Q{x + 192},{y + 188} {x + 172},{y + 188} L{x + 20},{y + 188} Q{x},{y + 188} {x},{y + 168} L{x},{y + 20} Q{x},{y} {x + 20},{y} Z", paint, LIGHT),
        _path(f"M{x + 34},{y + 30} L{x + 158},{y + 30} L{x + 158},{y + 80} L{x + 34},{y + 80} Z", dark, LW_DETAIL),
        _path(f"M{x + 34},{y + 108} L{x + 158},{y + 108} L{x + 158},{y + 158} L{x + 34},{y + 158} Z", dark, LW_DETAIL),
        *_shaded(f"M{x + 20},{y + 84} L{x + 172},{y + 84} L{x + 172},{y + 104} L{x + 20},{y + 104} Z", POLE, LIGHT),
    ]
    out += [_ell(x + px, y + py, 5, 5, POLE, 1.4) for px in (14, 178) for py in (24, 66, 122, 164)]
    out += [_ell(x + px, y + py, 5, 5, POLE, 1.4) for px in (60, 96, 132) for py in (14, 174)]
    return out


def _clipless_pedal(x: float, y: float, paint: str, dark: str) -> list[str]:
    """One clipless pedal from above, its box's corner at (``x``, ``y``): a rounded body with the
    cleat's front hook and rear spring, on its spindle."""
    body = f"M{x + 96},{y} Q{x + 192},{y + 6} {x + 192},{y + 96} Q{x + 192},{y + 196} {x + 96},{y + 196} Q{x},{y + 196} {x},{y + 96} Q{x},{y + 6} {x + 96},{y} Z"
    return [
        *_shaded(body, paint, LIGHT),
        _path(f"M{x + 46},{y + 22} Q{x + 96},{y + 4} {x + 146},{y + 22} L{x + 136},{y + 58} Q{x + 96},{y + 46} {x + 56},{y + 58} Z", POLE, LW_DETAIL),
        *_shaded(f"M{x + 36},{y + 130} L{x + 156},{y + 130} L{x + 150},{y + 176} Q{x + 96},{y + 190} {x + 42},{y + 176} Z", dark, LIGHT),
        _line(f"M{x + 60},{y + 150} L{x + 132},{y + 150} M{x + 60},{y + 162} L{x + 132},{y + 162}", 2, ' stroke-opacity=".7"', POLE),
        *_shaded(f"M{x + 6},{y + 84} L{x + 186},{y + 84} L{x + 186},{y + 108} L{x + 6},{y + 108} Z", POLE, LIGHT),
        _ell(x + 96, y + 96, 18, 18, dark, LW_DETAIL),
    ]


def bike_pedals(paint: str, fill: Fill, label: str | None, style: str = "flat") -> list[str]:
    """A pair of pedals from above, one behind the other: ``flat`` platforms with pins, or
    ``clipless`` bodies with their cleat springs."""
    dark = _shade(fill.base, 0.35)
    pedal = _clipless_pedal if style.lower() == "clipless" else _flat_pedal
    out = [_light(LIGHT), _shadow(200, 362, 160)]
    out += pedal(30, 32, paint, dark)
    out += pedal(178, 166, paint, dark)
    out.append(_highlight("M54,48 L190,48", 7, 0.45))
    return _label(out, label)


SHAPES = {"chain_lube": chain_lube, "bike_bottle": bike_bottle, "bike_saddle": bike_saddle,
          "bike_pedals": bike_pedals}  # fmt: skip
register(SHAPES)
