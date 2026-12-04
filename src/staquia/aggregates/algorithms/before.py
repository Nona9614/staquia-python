"""``value - 1``."""

from __future__ import annotations

from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def before(system: HasBase, value: D, trim: bool) -> D:
    """``value - 1``; ``trim`` removes the leading zeroes first."""
    base = system.base
    number = value.copy()
    number[0] -= 1
    if trim:
        number.compact()
    number.expand(1)
    n = number.lower
    while n <= number.upper and number[n] < 0:
        number[n] += base
        number[n + 1] -= 1
        n += 1
    if number[number.upper] <= 0:
        number.pop()
    return number
