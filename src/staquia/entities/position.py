"""A position: the string an item stores and sorts by."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

from staquia.aggregates import ordinal
from staquia.entities.signature import Signature


@dataclass(frozen=True, slots=True, eq=False)
class Position:
    """A position: ``N`` (a fixed number of digits) followed by ``Z`` (one digit or more), the most significant first.

    ``str(position)`` is the string to store, and positions sort exactly as their strings. It is a plain, immutable
    value: it keeps no reference to the system or the list that created it, only the ``signature`` of its digits, so
    it can be compared, hashed, copied and pickled freely.

    Two positions are equal when they have the same value: the zeroes at the end of ``Z`` don't change it
    (``"mmmmm!"`` and ``"mmmmm!!"`` are equal).

    >>> signature = Signature("!", "a", "z", 5)
    >>> start = Position.of(signature, [13] * 5, [0])
    >>> str(start), len(start), start.n, start.z
    ('mmmmm!', 6, (13, 13, 13, 13, 13), (0,))
    >>> start == Position.of(signature, [13] * 5, [0, 0])
    True
    >>> start < Position.of(signature, [13] * 5, [14])
    True
    """

    signature: Signature
    digits: tuple[int, ...]
    """Every digit, ``N`` followed by ``Z``, the most significant first: the zero character is ``0``, ``first`` is
    ``1`` and ``last`` is ``base - 1``."""
    measured: int = field(default=-1)
    """The length the threshold and the maximum length of the system are compared with, measured when the position
    was created: it doesn't count the zeroes that complete a stacked position or a short string (``5`` for
    ``"mmmmm!"``, ``2`` for a forged ``"ab"``). ``-1`` (the default) is the number of digits."""

    def __post_init__(self) -> None:
        if self.measured < 0:
            object.__setattr__(self, "measured", len(self.digits))

    @classmethod
    def of(cls, signature: Signature, n: Iterable[int], z: Iterable[int]) -> Position:
        """The position with these ``N`` and ``Z`` digits."""
        return cls(signature, (*n, *z))

    @property
    def n(self) -> tuple[int, ...]:
        """The digits of the ``N`` section, the most significant first."""
        return self.digits[: self.signature.ln]

    @property
    def z(self) -> tuple[int, ...]:
        """The digits of the ``Z`` section, the most significant first: the part that grows when an item is moved
        between two others. A stacked position has a single zero digit there."""
        return self.digits[self.signature.ln :]

    def __len__(self) -> int:
        """The length of the position string, in characters (``N`` plus ``Z``)."""
        return len(self.digits)

    def __str__(self) -> str:
        character = self.signature.character
        return "".join(character(digit) for digit in self.digits)

    def __repr__(self) -> str:
        return f'Position("{self}")'

    def __eq__(self, other: object) -> bool:
        return ordinal.compare(self, other) == 0 if isinstance(other, Position) else NotImplemented

    def __lt__(self, other: Position) -> bool:
        return ordinal.compare(self, other) < 0

    def __le__(self, other: Position) -> bool:
        return ordinal.compare(self, other) <= 0

    def __gt__(self, other: Position) -> bool:
        return ordinal.compare(self, other) > 0

    def __ge__(self, other: Position) -> bool:
        return ordinal.compare(self, other) >= 0

    def __hash__(self) -> int:
        return hash(ordinal.significant(self))
