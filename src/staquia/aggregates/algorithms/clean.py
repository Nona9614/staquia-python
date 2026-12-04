"""Shortens a middle value."""

from __future__ import annotations

from staquia.protocols.digits import D, DigitsLike


def clean(value: D, before: DigitsLike, after: DigitsLike) -> D:
    """Removes the least significant digits of ``value`` that are not needed to keep it between ``before`` and
    ``after``."""
    n = value.upper
    unset = value.lower - 1
    before_index = after_index = unset
    # The first digit, from the most significant, where value leaves one of its neighbors
    while n >= value.lower:
        if before[n] < value[n]:
            before_index = n
        if value[n] < after[n]:
            after_index = n
        if before_index != unset or after_index != unset:
            break
        n -= 1
    if before_index == unset and after_index == unset:
        return value
    # Then the first digit where it leaves the other one
    if after_index == unset:
        while n >= value.lower and value[n] >= after[n]:
            n -= 1
        if n < value.lower:
            return value
    else:
        while n >= value.lower and before[n] >= value[n]:
            n -= 1
        if n < value.lower:
            return value
    number = type(value)()
    number.upper = value.upper - n + value.lower
    number.lower = value.lower
    for i in range(value.upper, n - 1, -1):
        number[i - n + value.lower] = value[i]
    return number
