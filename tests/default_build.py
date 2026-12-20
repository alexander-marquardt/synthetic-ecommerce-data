"""The default industrial build, made once per pytest process and shared by every test file.

A shuffled order rebuilds a module fixture on every switch, and a build held per file
multiplies the memory a run holds. The lists are shared: no test may change one.
"""

from __future__ import annotations

from functools import cache
from typing import Any

from synthetic_ecommerce_data.core import emit
from synthetic_ecommerce_data.core.config import GeneratorConfig
from synthetic_ecommerce_data.domains.industrial.generate import generate


@cache
def default_build() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """``(flat, nested)`` documents of ``generate(GeneratorConfig())``."""
    built = generate(GeneratorConfig())
    return list(emit.iter_flat(built)), list(emit.iter_nested(built))
