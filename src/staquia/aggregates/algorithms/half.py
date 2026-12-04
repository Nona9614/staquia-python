"""The middle of two aligned numbers."""

from __future__ import annotations

from staquia.aggregates.algorithms.resolve_overflow import resolve_overflow
from staquia.aggregates.algorithms.substract import substract
from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def half(system: HasBase, before: D, after: D, round_up: bool) -> D:
    """The middle of two aligned numbers.

    It has one fractional digit (index ``-1``) when the half is not exact, unless ``round_up`` allows rounding it up
    and there is room for it.
    """
    base = system.base
    value = type(before)()
    value.lower = -1
    value.upper = before.upper
    # JavaScript works with halves (x.5), these are doubled to stay integers
    trailing2 = 0
    for i in range(value.upper, value.lower - 1, -1):
        q2 = after[i] + before[i] + trailing2
        m2 = q2 % 2
        value[i] = (q2 - m2) // 2
        trailing2 = m2 * base
    has_decimals = value[-1] != 0
    difference, negative = substract(system, after, before)
    roundable = not negative and not (difference.upper == 0 and difference[0] < 3)
    if not has_decimals:
        del value[-1]
        value.lower = 0
    elif round_up and roundable:
        del value[-1]
        value.lower = 0
        value[0] += 1
    resolve_overflow(system, value)
    return value
