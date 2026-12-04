"""Aligns two numbers and moves their common digits apart."""

from __future__ import annotations

from staquia.aggregates.number.compare import compare
from staquia.enums.half_mode import HalfMode
from staquia.protocols.digits import D


def compact_numbers(first: D, second: D, mode: HalfMode) -> tuple[D, D, D]:
    """Aligns both numbers, orders them and moves their common most significant digits apart.

    Returns ``(smaller, bigger, repeated)``: both numbers without their common digits (they are changed in place,
    pass copies to keep the originals) and the common digits, the most significant first.
    """
    diff = first.upper - second.upper
    shorter, size = (first, -diff) if diff < 0 else (second, diff)
    if size:
        if mode is HalfMode.BETWEEN:
            shorter.expand(size)
        else:
            shorter.extend(size)
    smaller, bigger = (second, first) if compare(first, second) > 0 else (first, second)
    # The common digits, from the most significant
    codes: list[int] = []
    index = smaller.upper
    while index > -1 and smaller[index] == bigger[index]:
        codes.append(smaller[index])
        smaller.pop()
        bigger.pop()
        index -= 1
    repeated = type(first)()
    repeated.upper = len(codes) - 1
    for i, code in enumerate(codes):
        repeated[repeated.upper - i] = code
    return smaller, bigger, repeated
