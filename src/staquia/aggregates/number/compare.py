"""The order of two numbers. ``Digits`` mounts it as its comparison operators."""

from __future__ import annotations

from staquia.protocols.digits import DigitsLike


def compare(left: DigitsLike, right: DigitsLike) -> int:
    """Compares two numbers aligned by their index ``0``, missing digits are zeroes.

    Returns ``-1``, ``0`` or ``1`` when ``left`` is smaller, equal or bigger, so leading zeroes don't count
    (``"!!n"`` equals ``"!n"``) and neither do trailing fractional zeroes.
    """
    min_upper = min(left.upper, right.upper)
    max_lower = max(left.lower, right.lower)
    # The digits above the shorter number, compared with zeroes
    for n in range(max(left.upper, right.upper), min_upper, -1):
        order = _order(left[n] if n <= left.upper else 0, right[n] if n <= right.upper else 0)
        if order:
            return order
    # The digits both numbers have
    for n in range(min_upper, max_lower - 1, -1):
        order = _order(left[n], right[n])
        if order:
            return order
    # The digits below the shorter number, compared with zeroes
    for n in range(max_lower - 1, min(left.lower, right.lower) - 1, -1):
        order = _order(left[n] if n >= left.lower else 0, right[n] if n >= right.lower else 0)
        if order:
            return order
    return 0


def _order(left: int, right: int) -> int:
    return (left > right) - (left < right)
