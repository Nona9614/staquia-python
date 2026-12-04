"""``value + 1``."""

from __future__ import annotations

from staquia.aggregates.algorithms.resolve_overflow import resolve_overflow
from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def after(system: HasBase, value: D, trim: bool) -> D:
    """``value + 1``; ``trim`` removes the leading zeroes first."""
    number = value.copy()
    number[0] += 1
    if trim:
        number.compact()
    number.expand(1)
    resolve_overflow(system, number)
    if number[number.upper] == 0:
        number.pop()
    return number
