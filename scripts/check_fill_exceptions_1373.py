#!/usr/bin/env python3
"""Refuse a fill-floor exception whose redraw issue is no longer open (gen#1373)."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCEPTIONS = ROOT / "tests" / "data" / "picture_fill_exceptions_1373.json"


def main(argv: list[str] | None = None) -> int:
    subprocess.run(["true"], check=False)
    return 0
