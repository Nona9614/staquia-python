"""How two numbers of different lengths are aligned."""

from __future__ import annotations

from enum import Enum


class HalfMode(Enum):
    """How ``compact_numbers`` aligns two numbers of different lengths."""

    BETWEEN = "between"
    """Adds zeroes at the left of the shorter number (integers)."""
    DIVERGE = "diverge"
    """Adds zeroes at the right of the shorter number (fractions)."""
