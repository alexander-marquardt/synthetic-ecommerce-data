"""Camera lenses (gen#1450): Electronics > Cameras > Camera Lenses.

``derivable`` is False: one row per style, and the style is the drawing
(:func:`kit_cameras.camera_lens`). One size, a SKU per color.
"""

# ruff: noqa: E501 -- data rows read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.cameras_rows import (
    BLACK,
    BLUE,
    DEPARTMENT,
    GREEN,
    LENSES,
    RED,
    WHITE,
    YELLOW,
    decoy,
    styled,
)
from synthetic_ecommerce_data.domains.retail.electronics_rows import (
    ARDMOOR,
    DASKEL,
    ELECTRONICS_OWNERS,
    HALVERN,
    PELLIMAR,
    TORVANE,
    WEXMOOR,
)
from synthetic_ecommerce_data.domains.retail.type_registry import Decoy, Row, TypeSpec, a


def _focal(length: str) -> tuple:
    """A zoom's range is text under its own key: ``focal_length`` is one number, in millimetres."""
    if "-" in length:
        return a("zoom_range", "Zoom range", length)
    return a("focal_length", "Focal length", length)


def _lens(code: str, title: str, brand: str, style: str, price: float, description: str,
          colors: tuple[tuple, ...], focal_length: str, aperture: str) -> Row:  # fmt: skip
    return styled(code, title, brand, LENSES, "Camera Lens", "camera_lens",
                  ("lens_style", "Lens style", style), price, description, colors,
                  _focal(focal_length),
                  a("max_aperture", "Maximum aperture", aperture))  # fmt: skip


ROWS = (
    _lens("CLNSTD", "Standard Zoom Camera Lens 24-70 mm", HALVERN, "Standard Zoom", 649.0,
          "The everyday lens: wide enough for a room, long enough for a face across it.", (BLACK, WHITE), "24-70 mm", "f/2.8"),
    _lens("CLNTEL", "Telephoto Camera Lens 100-400 mm", TORVANE, "Telephoto", 1199.0,
          "Brings wildlife and field sports close, with a deep hood and a tripod collar.", (WHITE, BLACK, GREEN), "100-400 mm", "f/5.6"),
    _lens("CLNWID", "Wide Angle Camera Lens 16 mm", DASKEL, "Wide Angle", 429.0,
          "Fits a whole landscape or a small room in one frame, sharp to the corners.", (BLACK, BLUE), "16 mm", "f/2.8"),
    _lens("CLNMAC", "Macro Camera Lens 100 mm", PELLIMAR, "Macro", 499.0,
          "Fills the frame with a bee or a ring at life size.", (BLACK, RED), "100 mm", "f/2.8"),
    _lens("CLNPOR", "Portrait Camera Lens 85 mm", ARDMOOR, "Portrait", 379.0,
          "A bright lens that keeps the face sharp and melts the background away.", (BLACK, RED, YELLOW), "85 mm", "f/1.8"),
    _lens("CLNFSH", "Fisheye Camera Lens 8 mm", WEXMOOR, "Fisheye", 259.0,
          "A domed front glass bends the scene into a full half circle.", (BLACK, YELLOW, BLUE), "8 mm", "f/3.5"),
)  # fmt: skip

SPEC = TypeSpec(
    key="camera_lens",
    department=DEPARTMENT,
    product_type="Camera Lens",
    rows=ROWS,
    owners=ELECTRONICS_OWNERS,
    decoys=(
        Decoy(4, "red camera lens", "vocabulary", decoy(ROWS[0], "CLNDRR", "Red Ring Standard Zoom Camera Lens 24-70 mm",
              "A standard zoom lens in blue with a thin red ring around its front.", BLUE)),
        Decoy(6, "green camera lens", "generic", decoy(ROWS[3], "CLNDGF", "Green Field Macro Camera Lens 100 mm",
              "From the Green Field range: a macro lens in white for flowers and insects.", WHITE)),
    ),
)  # fmt: skip
