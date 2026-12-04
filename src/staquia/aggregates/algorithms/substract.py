"""``left - right``."""

from __future__ import annotations

from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def substract(system: HasBase, left: D, right: D) -> tuple[D, bool]:
    """``left - right``, as its magnitude and whether it is negative."""
    base = system.base
    result = type(left)()
    left = left.copy()
    x = right.lower
    while x <= right.upper:
        value = left[x] - right[x]
        if value < 0:
            left[x + 1] -= 1
            value += base
        result[x] = value
        x += 1
    result.upper = x - 1
    negative = left[x] == -1
    if negative:
        result.upper = x
        # The complement: base ** x - result
        restore = type(left)()
        restore[x] = 1
        for i in range(x + 1):
            value = restore[i] - result[i]
            if value < 0:
                restore[i + 1] -= 1
                value += base
            result[i] = value
    result.compact()
    return result, negative
