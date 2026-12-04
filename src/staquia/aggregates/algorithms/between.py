"""The middle of two integers."""

from __future__ import annotations

from staquia.aggregates.algorithms.compact_numbers import compact_numbers
from staquia.aggregates.algorithms.half import half
from staquia.enums.half_mode import HalfMode
from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def between(system: HasBase, before: D, after: D, round_up: bool) -> D:
    """The middle of two integers."""
    smaller, bigger, repeated = compact_numbers(before.copy(), after.copy(), HalfMode.BETWEEN)
    value = half(system, smaller, bigger, round_up)
    value.stack(repeated)
    return value
