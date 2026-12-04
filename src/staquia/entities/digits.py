"""The numbers of the algorithms."""

from __future__ import annotations

from collections.abc import Iterable
from typing import TYPE_CHECKING, Final

from staquia.aggregates.number import compare, shape

if TYPE_CHECKING:
    # typing.Self needs Python 3.11, typing_extensions only exists for the type checker
    from typing_extensions import Self

CAPACITY: Final = 128
"""The number of slots, enough for every index the algorithms reach with positions of up to ``MAX_LENGTH`` digits
(from about ``-MAX_LENGTH - 1`` to ``2 * MAX_LENGTH + 2``)."""

OFFSET: Final = 48
"""The slot of the index ``0``."""


class Digits:
    """A number of any base, stored by the index of each digit.

    The index ``0`` is the least significant digit and negative indexes are fractional digits; ``lower`` and
    ``upper`` are the indexes of the least and the most significant digit. The digits live in a fixed list where a
    digit that was never set is ``0``, like the Rust crate, so copying a number is copying one list.

    It behaves like a Python container: ``number[key]`` reads and writes a digit (``number[key] += 1`` adds to it,
    ``del number[key]`` removes it), ``len(number)`` counts the digits between both bounds (an empty number is
    falsy), and ``<``, ``==``... compare the values, ignoring leading zeroes. The methods that change its shape keep
    the exact semantics of the JavaScript and Rust ones, because the positions must be identical in every language.

    >>> number = Digits.from_digits([1, 2, 3])
    >>> number[0], number[2], len(number)
    (3, 1, 3)
    >>> number.expand(2)
    >>> number
    Digits([0, 0, 1, 2, 3], lower=0)
    >>> number == Digits.from_digits([1, 2, 3])
    True
    """

    __slots__ = ("_map", "lower", "upper")

    def __init__(self) -> None:
        self._map = [0] * CAPACITY
        self.lower = 0
        self.upper = 0

    @classmethod
    def from_digits(cls, digits: Iterable[int]) -> Self:
        """The number with these digits, the most significant first, at the indexes ``len(digits) - 1`` to ``0``.

        >>> Digits.from_digits([26, 0])
        Digits([26, 0], lower=0)
        """
        values = list(digits)
        number = cls()
        number.upper = len(values) - 1
        for i, digit in enumerate(reversed(values)):
            number[i] = digit
        return number

    def __getitem__(self, key: int) -> int:
        slot = key + OFFSET
        return self._map[slot] if 0 <= slot < CAPACITY else 0

    def __setitem__(self, key: int, value: int) -> None:
        slot = key + OFFSET
        if 0 <= slot < CAPACITY:
            self._map[slot] = value
        else:
            # The capacity covers every index the algorithms reach with valid systems
            assert value == 0, f"digit index {key} out of the capacity"

    def __delitem__(self, key: int) -> None:
        self[key] = 0

    def copy(self) -> Self:
        """A copy with only the digits inside the bounds, of the same class (JavaScript ``clone``)."""
        number = type(self)()
        for i in range(self.lower, self.upper + 1):
            number[i] = self[i]
        number.lower = self.lower
        number.upper = self.upper
        return number

    __copy__ = copy

    pop = shape.pop
    compact = shape.compact
    expand = shape.expand
    extend = shape.extend
    stack = shape.stack
    shrink = shape.shrink
    is_zero = shape.is_zero
    __len__ = shape.length

    def __eq__(self, other: object) -> bool:
        return compare(self, other) == 0 if isinstance(other, Digits) else NotImplemented

    def __lt__(self, other: Digits) -> bool:
        return compare(self, other) < 0

    def __le__(self, other: Digits) -> bool:
        return compare(self, other) <= 0

    def __gt__(self, other: Digits) -> bool:
        return compare(self, other) > 0

    def __ge__(self, other: Digits) -> bool:
        return compare(self, other) >= 0

    # Mutable, so it can't be a dict key or live in a set
    __hash__ = None  # type: ignore[assignment]

    def __repr__(self) -> str:
        digits = [self[i] for i in range(self.upper, self.lower - 1, -1)]
        return f"Digits({digits}, lower={self.lower})"
