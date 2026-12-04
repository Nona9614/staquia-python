"""``number / divisor``."""

from __future__ import annotations

from staquia.protocols.digits import D
from staquia.protocols.system import HasBase


def divide(system: HasBase, number: D, divisor: int) -> D:
    """``number / divisor`` of an integer by a positive integer, rounded down and without leading zeroes."""
    base = system.base
    quotient = type(number)()
    quotient.upper = number.upper
    remainder = 0
    for n in range(number.upper, -1, -1):
        quotient[n], remainder = divmod(remainder * base + number[n], divisor)
    quotient.compact()
    return quotient
