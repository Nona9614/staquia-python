"""What the number functions need from a number."""

from __future__ import annotations

from typing import Protocol, TypeVar


class DigitsLike(Protocol):
    """A number of any base stored by the index of each digit, with a ``lower`` and an ``upper`` bound.

    The index ``0`` is the least significant digit and negative indexes are fractional digits. Reading a digit that
    was never set gives ``0``. ``Digits`` implements it; a custom class must also create an empty number when called
    without arguments, the algorithms create their numbers with ``type(number)()``.
    """

    lower: int
    upper: int

    def __getitem__(self, key: int, /) -> int: ...

    def __setitem__(self, key: int, value: int, /) -> None: ...

    def __delitem__(self, key: int, /) -> None: ...

    def __len__(self) -> int: ...

    def copy(self: D) -> D:
        """A copy with only the digits inside the bounds."""
        ...

    def expand(self, size: int, /) -> None: ...

    def extend(self, size: int, /) -> None: ...

    def stack(self, other: DigitsLike, /) -> None: ...

    def compact(self) -> None: ...

    def pop(self) -> None: ...


D = TypeVar("D", bound=DigitsLike)
"""The class of the digits an algorithm receives: the numbers it creates have the same class."""
