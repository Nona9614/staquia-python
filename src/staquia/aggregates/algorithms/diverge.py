"""The middle of two fractions."""

from __future__ import annotations

from staquia.aggregates.algorithms.clean import clean
from staquia.aggregates.algorithms.compact_numbers import compact_numbers
from staquia.aggregates.algorithms.half import half
from staquia.enums.half_mode import HalfMode
from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def diverge(system: HasBase, first: D, second: D) -> D:
    """The middle of two fractions, as short as possible."""
    smaller, bigger, repeated = compact_numbers(first.copy(), second.copy(), HalfMode.DIVERGE)
    value = clean(half(system, smaller, bigger, True), smaller, bigger)
    value.stack(repeated)
    return value
