"""The conversions between positions and the numbers of the algorithms."""

from __future__ import annotations

from typing import Protocol

from staquia.aggregates.algorithms.after import after
from staquia.aggregates.number.compare import compare
from staquia.entities.digits import Digits
from staquia.protocols.system import HasBase


class HasDigits(Protocol):
    """A position: every digit, ``N`` followed by ``Z``, the most significant first."""

    @property
    def digits(self) -> tuple[int, ...]: ...


def raw(position: HasDigits) -> Digits:
    """Every digit of a position as a number."""
    return Digits.from_digits(position.digits)


def floor(position: HasDigits, width: int) -> Digits:
    """A position as an integer of ``width`` digits, rounded down.

    Completed with zeroes when it is shorter, and without the digits after ``width`` when it is longer.
    """
    length = len(position.digits)
    number = raw(position)
    if width >= length:
        number.extend(width - length)
    else:
        number.shrink(length - width)
    return number


def ceil(system: HasBase, position: HasDigits, width: int) -> Digits:
    """A position as an integer of ``width`` digits, rounded up: its ``floor``, plus one when a digit after ``width``
    is not a zero."""
    number = floor(position, width)
    length = len(position.digits)
    if width >= length:
        return number
    # The floor scaled back to the whole position: equal when every dropped digit is a zero
    scaled = number.copy()
    scaled.extend(length - width)
    return number if compare(scaled, raw(position)) == 0 else after(system, number, False)
