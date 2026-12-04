"""Moves the digits that reached the base to the next index."""

from __future__ import annotations

from staquia.protocols.digits import DigitsLike
from staquia.protocols.system import HasBase


def resolve_overflow(system: HasBase, number: DigitsLike) -> None:
    """Moves to the next index every digit equal to or bigger than the base."""
    base = system.base
    n = number.lower
    while n <= number.upper:
        if number[n] >= base:
            number[n] -= base
            number[n + 1] += 1
        n += 1
