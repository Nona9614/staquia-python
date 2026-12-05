"""The positions of many values at once: filling the missing ones, or spacing every one again."""

from __future__ import annotations

from staquia.aggregates import forger
from staquia.entities.number_system import NumberSystem
from staquia.entities.position import Position
from staquia.errors.position import PositionError
from staquia.result import Err, Ok


def fill(system: NumberSystem, positions: list[Position | None]) -> bool:
    """Gives a position to every ``None`` between the ones that have it, without changing those.

    Returns ``False`` if they don't fit (the positions are then spaced again with ``respace``). A run between two
    positions is filled by halves, so the new positions stay as short as possible.
    """

    def bisect(start: int, end: int, left: Position, right: Position) -> bool:
        if start >= end:
            return True
        middle = (start + end) >> 1
        match forger.core(system, left, right):
            case Ok(core):
                positions[middle] = core
                return bisect(start, middle, left, core) and bisect(middle + 1, end, core, right)
        return False

    i = 0
    while i < len(positions):
        if positions[i] is not None:
            i += 1
            continue
        # The run of entries without position is [i, j)
        j = i
        while j < len(positions) and positions[j] is None:
            j += 1
        left = positions[i - 1] if i > 0 else None
        right = positions[j] if j < len(positions) else None
        if left is not None and right is not None:
            if not bisect(i, j, left, right):
                return False
        elif not stack(system, positions, i, j, left, right):
            return False
        i = j
    return True


def stack(
    system: NumberSystem,
    positions: list[Position | None],
    start: int,
    end: int,
    left: Position | None,
    right: Position | None,
) -> bool:
    """Fills ``[start, end)`` with stacked positions: before ``right``, or after ``left`` (from ``start`` without
    either). ``False`` if they don't fit."""
    if right is not None:
        reference = right
        for k in range(end - 1, start - 1, -1):
            match forger.previous(system, reference):
                case Ok(reference):
                    positions[k] = reference
                case _:
                    return False
        return True
    result = forger.next(system, left) if left is not None else forger.start(system)
    for k in range(start, end):
        if isinstance(result, Err):
            return False
        positions[k] = result.value
        if k + 1 < end:
            result = forger.next(system, result.value)
    return True


def respace(system: NumberSystem, positions: list[Position | None]) -> PositionError | None:
    """Gives every entry a new position, stacked from ``start``: the error if they don't fit."""
    result = forger.start(system)
    for i in range(len(positions)):
        if isinstance(result, Err):
            return result.error
        positions[i] = result.value
        if i + 1 < len(positions):
            result = forger.next(system, result.value)
    return None
