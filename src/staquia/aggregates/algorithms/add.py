"""``left + right``."""

from __future__ import annotations

from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def add(system: HasBase, left: D, right: D) -> D:
    """``left + right`` of two integers.

    The result keeps the length of the longest one (its leading zeroes too), and grows one digit only when the sum
    carries beyond it.
    """
    base = system.base
    total = type(left)()
    upper = max(left.upper, right.upper)
    carry = 0
    for n in range(upper + 1):
        digit = left[n] + right[n] + carry
        carry = int(digit >= base)
        total[n] = digit - carry * base
    total.upper = upper
    if carry:
        total.upper += 1
        total[total.upper] = carry
    return total
