"""Cameras (gen#1450): Electronics > Cameras > Digital, Action and Instant Cameras.

``derivable`` is False: one row per style, and the style is the drawing
(:func:`kit_cameras.camera`). One size, a SKU per color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.cameras_rows import (
    ACTION,
    BLACK,
    BLUE,
    DEPARTMENT,
    DIGITAL,
    GREEN,
    INSTANT,
    RED,
    WHITE,
    YELLOW,
    decoy,
    styled,
)
from synthetic_ecommerce_data.domains.retail.electronics_rows import (
    ARDMOOR,
    CINDREL,
    DASKEL,
    DUNVALE,
    ELECTRONICS_OWNERS,
    HALVERN,
    MARRICK,
    PELLIMAR,
    TORVANE,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _cam(code: str, title: str, brand: str, path: tuple[str, ...], style: str, price: float,
         description: str, colors: tuple[tuple, ...], feature: str, resolution: str = "") -> Row:  # fmt: skip
    attrs = [a("camera_feature", "Camera feature", feature)]
    if resolution:  # an instant camera prints on film: it has none
        attrs.append(a("photo_resolution", "Photo resolution", resolution))
    return styled(code, title, brand, path, "Camera", "camera",
                  ("camera_style", "Camera style", style), price, description, colors, *attrs)  # fmt: skip


ROWS = (
    _cam("CAMCMP", "Compact Digital Camera with Optical Zoom", CINDREL, DIGITAL, "Compact", 149.0,
         "A slim camera for a pocket, with an 8x zoom and a flash for indoor shots.", (BLACK, RED, BLUE), "Optical Zoom", "20 MP"),
    _cam("CAMBRG", "Bridge Digital Camera with 50x Zoom", DASKEL, DIGITAL, "Bridge", 379.0,
         "One fixed lens that goes from a wide view to a distant bird, with a deep grip to hold it steady.", (BLACK, BLUE), "Long Zoom", "20 MP"),
    _cam("CAMMIR", "Mirrorless Digital Camera", HALVERN, DIGITAL, "Mirrorless", 899.0,
         "A light body with a large sensor, fast autofocus and lenses you can change.", (BLACK, WHITE, RED), "Interchangeable Lens", "26 MP"),
    _cam("CAMSLR", "DSLR Digital Camera", TORVANE, DIGITAL, "DSLR", 749.0,
         "A clear eyepiece, a firm grip and a battery that lasts for 900 photos.", (BLACK, RED), "Interchangeable Lens", "24 MP"),
    _cam("CAMWPF", "Waterproof Digital Camera", ARDMOOR, DIGITAL, "Waterproof", 229.0,
         "Takes photos down to 50 feet under water and survives a drop on the rocks.", (YELLOW, BLUE, GREEN), "Waterproof", "16 MP"),
    _cam("CAMRET", "Retro Digital Camera", PELLIMAR, DIGITAL, "Retro", 329.0,
         "Metal dials and a textured wrap on the outside, a 24 MP sensor on the inside.", (GREEN, BLACK, RED), "Viewfinder", "24 MP"),
    _cam("CAMACT", "4K Action Camera with Image Stabilization", MARRICK, ACTION, "Action", 199.0,
         "A small, tough camera that clips to a helmet or handlebar and keeps the video smooth.", (BLACK, WHITE, YELLOW), "Image Stabilization", "12 MP"),
    _cam("CAMINS", "Instant Camera with Built-In Flash", DUNVALE, INSTANT, "Instant", 79.0,
         "Press the button and a printed photo slides out, ready to share in minutes.", (WHITE, BLUE, YELLOW, GREEN), "Instant Prints"),
)  # fmt: skip

SPEC = TypeSpec(
    key="camera",
    department=DEPARTMENT,
    product_type="Camera",
    rows=ROWS,
    owners=ELECTRONICS_OWNERS,
    decoys=(
        Decoy(4, "red camera", "vocabulary", decoy(ROWS[4], "CAMDRS", "Red Strap Waterproof Digital Camera",
              "A waterproof camera in black that comes with a floating red wrist strap.", BLACK)),
        Decoy(6, "blue camera", "generic", decoy(ROWS[5], "CAMDBH", "Blue Hour Retro Digital Camera",
              "From the Blue Hour range: a retro camera in white with metal dials.", WHITE)),
    ),
)  # fmt: skip
