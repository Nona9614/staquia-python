"""The functions that change the length of a number. ``Digits`` mounts them as its methods."""

from __future__ import annotations

from staquia.protocols.digits import DigitsLike


def pop(number: DigitsLike) -> None:
    """Removes the most significant digit."""
    del number[number.upper]
    number.upper -= 1


def compact(number: DigitsLike) -> None:
    """Removes the zeroes at the left; a number of only zeroes becomes the single digit ``0``."""
    upper = number.upper
    n = number.upper
    while n >= number.lower and number[n] == 0:
        del number[n]
        upper -= 1
        n -= 1
    if upper < 0:
        number.lower = 0
        upper = 0
        number[0] = 0
    number.upper = upper


def expand(number: DigitsLike, size: int) -> None:
    """Adds ``size`` zeroes at the left."""
    upper = number.upper
    number.upper = upper + size
    for i in range(upper + 1, upper + size + 1):
        number[i] = 0


def extend(number: DigitsLike, size: int) -> None:
    """Shifts the digits from the index ``0`` by ``size`` and fills the gap with zeroes.

    It always shifts from the index ``0`` (not from ``lower``), like JavaScript and Rust, so the positions stay
    identical in every language.
    """
    upper = number.upper
    number.upper = upper + size
    for n in range(upper, -1, -1):
        number[n + size] = number[n]
    for n in range(size):
        number[n] = 0


def stack(number: DigitsLike, other: DigitsLike) -> None:
    """Writes the digits of ``other`` at the left of this number."""
    upper = number.upper
    for i in range(other.lower, other.upper + 1):
        upper += 1
        number[upper] = other[i]
    number.upper = upper


def shrink(number: DigitsLike, size: int) -> None:
    """Removes the ``size`` least significant digits, the opposite of ``extend``.

    The number divided by ``base ** size``, rounded down. Shrinking every digit leaves the single digit ``0``.
    """
    if size <= 0:
        return
    upper = number.upper
    for n in range(number.lower, upper - size + 1):
        number[n] = number[n + size]
    for n in range(max(upper - size + 1, number.lower), upper + 1):
        del number[n]
    number.upper = max(upper - size, number.lower)


def length(number: DigitsLike) -> int:
    """The number of digits between both bounds, ``0`` for an empty number (``upper < lower``)."""
    return max(number.upper - number.lower + 1, 0)


def is_zero(number: DigitsLike) -> bool:
    """Whether the number is the single digit zero."""
    return number.upper == 0 and number.lower == 0 and number[0] == 0
