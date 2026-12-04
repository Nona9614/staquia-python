"""The direction of ``next`` and ``previous``."""

from __future__ import annotations

from enum import Enum


class Direction(str, Enum):
    """The direction asked to ``next`` (``NEXT``) or ``previous`` (``PREVIOUS``).

    >>> Direction.NEXT == "next"
    True
    """

    NEXT = "next"
    PREVIOUS = "previous"

    def __str__(self) -> str:
        return self.value
