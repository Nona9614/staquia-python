"""What the errors need from a position."""

from __future__ import annotations

from typing import Protocol


class PositionLike(Protocol):
    """Any position: ``str()`` gives the string to store and ``len()`` its length in digits.

    ``Position`` implements it, and so must a custom position class given to a system.
    """

    def __str__(self) -> str: ...

    def __len__(self) -> int: ...
