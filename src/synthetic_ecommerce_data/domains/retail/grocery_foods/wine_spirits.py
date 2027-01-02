"""Wine, cider, perry, mead, spirits and fortified wine: a bottle with no label list."""

from __future__ import annotations

NO_LIST = frozenset(
    {
        "CDR", "FPT", "FSY", "FVM", "MED", "PRY", "SGN", "SRM", "STQ", "SVD",
        "SWH", "WCH", "WRD", "WRS", "WSP", "WWH",
    }
)  # fmt: skip
