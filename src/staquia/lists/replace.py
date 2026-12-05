"""Loading the stored rows into a list."""

from __future__ import annotations

from collections.abc import Hashable, Iterable
from typing import TYPE_CHECKING

from staquia.entities.number_system import NumberSystem
from staquia.entities.position import Position
from staquia.errors.lexical import LexicalError
from staquia.errors.position import PositionError
from staquia.lists.item import LexicalItem, T, stored_position
from staquia.lists.spacing import fill, respace
from staquia.result import Err, Ok, Result

if TYPE_CHECKING:
    from staquia.lists.lexical_list import LexicalList


def replace(
    self: LexicalList[T], values: Iterable[T], *, untrusted: bool = False
) -> Result[tuple[list[LexicalItem[T]], LexicalList[T]], LexicalError]:
    """Replaces the content of the list with these values (``LexicalList.set``): the rows read ``ORDER BY position``.

    Trusted (the default), the values must come sorted by valid positions: it only checks them, with one comparison
    per row. ``untrusted=True`` repairs them instead: sorts them by position (the values without one go at the end),
    gives a new position to the empty, invalid and repeated ones, and spaces every position again if they don't fit.

    Returns the affected items (the rows to save, none for valid rows) and the list. On failure nothing changes.
    """
    rows = list(values)
    if error := check_ids(rows):
        return Err(error)
    # Forges the positions without writing them into the values: nothing must change on failure
    originals = forge_rows(self._system.system, rows, untrusted)
    if isinstance(originals, LexicalError):
        return Err(originals)
    if untrusted:
        order, positions = repaired(self._system.system, originals)
        if isinstance(positions, PositionError):
            return Err(LexicalError.from_position(positions))
    else:
        order, positions = list(range(len(rows))), originals
        for i in range(1, len(rows)):
            previous, current = positions[i - 1], positions[i]
            assert previous is not None and current is not None
            if not previous < current:
                before, row = rows[i - 1], rows[i]
                return Err(
                    LexicalError.not_ordered(i, before.id, stored_position(before), row.id, stored_position(row))
                )
    # Everything is valid: replaces the content
    self.clear()
    affected: list[LexicalItem[T]] = []
    previous_id: Hashable | None = None
    for position, index in zip(positions, order, strict=True):
        assert position is not None
        value = rows[index]
        item = LexicalItem(value, position)
        if originals[index] != position:
            affected.append(item)
        item._previous = previous_id
        if previous_id is not None:
            self._items[previous_id]._next = value.id
        else:
            self._first = value.id
        self._items[value.id] = item
        previous_id = value.id
    self._last = previous_id
    return Ok((affected, self))


def check_ids(rows: list[T]) -> LexicalError | None:
    """Every row needs an id, and a different one."""
    ids: set[Hashable] = set()
    for row in rows:
        if row.id is None:
            return LexicalError.invalid_id()
        if row.id in ids:
            return LexicalError.duplicate_id(row.id)
        ids.add(row.id)
    return None


def forge_rows(system: NumberSystem, rows: list[T], untrusted: bool) -> list[Position | None] | LexicalError:
    """The stored position of every row: ``None`` for the empty or invalid ones, an error if they must be valid."""
    originals: list[Position | None] = []
    for row in rows:
        stored = stored_position(row)
        reason: PositionError | None = None
        if stored:
            forged = system.forge(stored)
            if isinstance(forged, Ok):
                originals.append(forged.value)
                continue
            reason = forged.error
        if not untrusted:
            return LexicalError.invalid_position(row.id, stored, reason)
        originals.append(None)
    return originals


def repaired(
    system: NumberSystem, originals: list[Position | None]
) -> tuple[list[int], list[Position | None] | PositionError]:
    """The order of untrusted rows and their final positions.

    Sorted by position (stable), the rows without one at the end. Equal positions keep the first one, the others get
    a new position after it; if the missing positions don't fit, every position is spaced again.
    """
    positioned = sorted((i for i, p in enumerate(originals) if p is not None), key=lambda i: _position(originals, i))
    order = positioned + [i for i, p in enumerate(originals) if p is None]
    positions = [originals[i] for i in order]
    kept: Position | None = None
    for k, position in enumerate(positions):
        if position is not None and kept is not None and position == kept:
            positions[k] = None
        elif position is not None:
            kept = position
    if not fill(system, positions) and (error := respace(system, positions)):
        return order, error
    return order, positions


def _position(originals: list[Position | None], index: int) -> Position:
    position = originals[index]
    assert position is not None
    return position
