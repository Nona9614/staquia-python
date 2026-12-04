"""Spacing many positions at once: the room check of ``sort`` and ``rebalance``, and the spread of ``repair``."""

from __future__ import annotations

from staquia.aggregates import algorithms, composer, forger
from staquia.entities.position import Position
from staquia.enums.direction import Direction
from staquia.errors.position import SystemOverflowError
from staquia.protocols.system import SystemLike
from staquia.result import Ok


def stack_room(system: SystemLike, count: int) -> SystemOverflowError | None:
    """Whether ``count`` positions can be stacked from ``start`` with ``next``, without creating them.

    The last one is ``start + (count - 1)`` in ``N``, one addition of ``ln`` digits. Returns ``None`` when they fit,
    or the error the last ``next`` would return.
    """
    signature = system.signature
    base = system.base
    middle = signature.code(signature.middle()) or 0
    remaining = max(count - 1, 0)
    carry = 0
    for _ in range(signature.ln):
        carry = (middle + remaining % base + carry) // base
        remaining //= base
    if carry == 0 and remaining == 0:
        return None
    # next stops at the last value of N: every digit is the last one
    edge = Position(signature, (*(base - 1,) * signature.ln, 0), signature.ln)
    return SystemOverflowError(edge, len(edge), system.lmax, Direction.NEXT)


def spread(system: SystemLike, left: Position, right: Position, count: int) -> list[Position] | None:
    """``count`` positions spread evenly between ``left`` and ``right``, as short as possible.

    Never longer than ``ln + 2`` digits (nor reaching the threshold): ``None`` if they don't fit in that length. Each
    length ``width`` is tried from ``ln + 1``: ``left`` is read rounded down and ``right`` rounded up, and the gap
    between them is divided in ``count + 1`` equal steps. The zeroes at the end of ``Z`` are removed, keeping one
    digit, like JavaScript and Rust.
    """
    ln = system.signature.ln
    limit = min(ln + 2, max(system.lthreshold - 1, 0), system.lmax)
    for width in range(ln + 1, limit + 1):
        low = composer.floor(left, width)
        high = composer.ceil(system, right, width)
        gap, _ = algorithms.substract(system, high, low)
        step = algorithms.divide(system, gap, count + 1)
        if step.is_zero():
            continue
        current = low
        positions = []
        for _ in range(count):
            current = algorithms.add(system, current, step)
            number = current.copy()
            # The zeroes at the end of Z, keeping one digit
            while number.upper > ln and number[0] == 0:
                number.shrink(1)
            match forger.compose(system, number):
                case Ok(position):
                    positions.append(position)
                case _:
                    return None
        return positions
    return None
