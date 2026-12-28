"""Camera accessories (gen#1450): Electronics > Cameras > Camera Accessories.

Studio flashes, smartphone video kits and follow focus units. ``derivable`` is False: one row per
style, and the style is the drawing (:func:`kit_cameras.studio_flash`,
:func:`kit_cameras.phone_video_kit` and :func:`kit_cameras.follow_focus`). One size, a SKU per
color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.cameras_rows import (
    BLACK,
    BLUE,
    DEPARTMENT,
    FLASHES,
    FOLLOW_FOCUS,
    GREEN,
    RED,
    VIDEO_KITS,
    WHITE,
    YELLOW,
    decoy,
    styled,
)
from synthetic_ecommerce_data.domains.retail.electronics_rows import (
    BOLTWICK,
    CINDREL,
    DUNVALE,
    ELECTRONICS_OWNERS,
    MARRICK,
    MERVANE,
    NIMBREL,
    QUORRIN,
    WEXMOOR,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a

_TYPE = "Camera Accessory"


def _flash(code: str, title: str, brand: str, head: str, price: float, description: str,
           colors: tuple[tuple, ...], energy: str) -> Row:  # fmt: skip
    return styled(code, title, brand, FLASHES, _TYPE, "studio_flash",
                  ("flash_head", "Flash head", head), price, description, colors,
                  a("flash_energy", "Flash energy", energy))  # fmt: skip


def _kit(code: str, title: str, brand: str, style: str, price: float, description: str,
         colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return styled(code, title, brand, VIDEO_KITS, _TYPE, "phone_video_kit",
                  ("video_kit_style", "Video kit style", style), price, description, colors,
                  a("kit_contents", "Kit contents", "Phone Holder, Light, Microphone"))  # fmt: skip


def _focus(code: str, title: str, brand: str, style: str, price: float, description: str,
           colors: tuple[tuple, ...]) -> Row:  # fmt: skip
    return styled(code, title, brand, FOLLOW_FOCUS, _TYPE, "follow_focus",
                  ("follow_focus_style", "Follow focus style", style), price, description, colors,
                  a("rod_size", "Rod size", "15 mm"))  # fmt: skip


ROWS = (
    _flash("CAXSBX", "Studio Flash with Softbox", MARRICK, "Softbox", 189.0,
           "A flash behind a wide cloth front, for soft light on faces and products.", (BLACK, RED), "300 Ws"),
    _flash("CAXUMB", "Studio Flash with Umbrella", QUORRIN, "Umbrella", 129.0,
           "Bounces the flash off an open umbrella to light a whole group evenly.", (WHITE, BLACK, YELLOW), "200 Ws"),
    _flash("CAXBTY", "Studio Flash with Beauty Dish", WEXMOOR, "Beauty Dish", 249.0,
           "A shallow metal dish gives crisp, flattering light for close portraits.", (WHITE, BLACK), "400 Ws"),
    _flash("CAXBRN", "Studio Flash with Barn Doors", BOLTWICK, "Barn Doors", 209.0,
           "Four hinged flaps aim the light and keep it off the backdrop.", (BLACK, GREEN), "300 Ws"),
    _kit("CAXTRI", "Smartphone Video Kit with Tripod", NIMBREL, "Tripod", 59.0,
         "A phone holder on a short tripod, with a clip-on light and a microphone.", (BLACK, RED, BLUE)),
    _kit("CAXGRP", "Smartphone Video Kit with Hand Grip", CINDREL, "Hand Grip", 69.0,
         "Two side handles steady the phone while you walk, with a light and a microphone on top.", (BLACK, BLUE, GREEN)),
    _kit("CAXRNG", "Smartphone Video Kit with Ring Light", DUNVALE, "Ring Light", 49.0,
         "The phone sits inside a dimmable ring light, with a small desk microphone beside it.", (BLACK, WHITE)),
    _kit("CAXARM", "Smartphone Video Kit with Desk Arm", MERVANE, "Desk Arm", 89.0,
         "A folding arm holds the phone over the desk, with a light, a microphone and a small mixer.", (BLACK, YELLOW, WHITE)),
    _focus("CAXFSW", "Follow Focus Unit with Single Wheel", QUORRIN, "Single Wheel", 119.0,
           "Turn the wheel to pull focus smoothly, and mark your points on the wipe-clean disk.", (BLACK, BLUE)),
    _focus("CAXFDW", "Follow Focus Unit with Dual Wheels", MARRICK, "Dual Wheel", 179.0,
           "A wheel on each side, so the operator or an assistant can pull focus.", (BLACK, GREEN)),
    _focus("CAXFHC", "Follow Focus Unit with Hand Crank", BOLTWICK, "Hand Crank", 149.0,
           "A long crank arm makes a slow, even focus pull easy from behind the camera.", (BLACK, RED)),
    _focus("CAXFWL", "Wireless Follow Focus Unit", WEXMOOR, "Wireless", 399.0,
           "A handset turns the lens motor from up to 300 feet away.", (BLACK, BLUE, YELLOW)),
)  # fmt: skip

SPEC = TypeSpec(
    key="camera_accessory",
    department=DEPARTMENT,
    product_type=_TYPE,
    rows=ROWS,
    owners=ELECTRONICS_OWNERS,
    decoys=(
        Decoy(4, "red studio flash", "vocabulary", decoy(ROWS[3], "CAXDRF", "Red Filter Studio Flash with Barn Doors",
              "A studio flash in white, supplied with a clip-in red filter.", WHITE)),
        Decoy(6, "green video kit", "generic", decoy(ROWS[6], "CAXDGR", "Green Room Smartphone Video Kit with Ring Light",
              "From the Green Room range: a ring light, phone holder and microphone in blue.", BLUE)),
    ),
)  # fmt: skip
