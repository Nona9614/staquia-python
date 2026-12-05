"""Moving an item between two others."""

from __future__ import annotations

from collections.abc import Hashable
from typing import TYPE_CHECKING

from staquia.aggregates.forger import PositionResult
from staquia.errors.lexical import LexicalError
from staquia.lists.item import LexicalItem, T
from staquia.lists.links import unlink
from staquia.result import Err, Ok, Result

if TYPE_CHECKING:
    from staquia.lists.lexical_list import LexicalList


def move(
    self: LexicalList[T], item_id: Hashable, after: Hashable | None = None, before: Hashable | None = None
) -> Result[LexicalItem[T], LexicalError]:
    """Moves an item right after ``after`` and right before ``before``: only its position changes, it is the row to
    save.

    Pass both neighbors, or only ``after`` to move it to the end, or only ``before`` to move it to the start. They
    must be next to each other once the item leaves its place. An item that is already there doesn't change.
    """
    item = self._items.get(item_id)
    if item is None:
        return Err(LexicalError.not_found(item_id))
    for neighbor in (after, before):
        if neighbor is not None and neighbor not in self._items:
            return Err(LexicalError.not_found(neighbor))
    left = None if after is None else self._items[after]
    right = None if before is None else self._items[before]
    if error := check_place(item, left, right, after, before):
        return Err(error)
    # Already in the requested place, nothing to do
    if item.previous == after and item.next == before:
        return Ok(item)
    result = new_position(self, left, right)
    if isinstance(result, Err):
        return Err(LexicalError.from_position(result.error, item_id))
    # Unlinks the item from its place and wires it into the new one
    unlink(self, item.previous, item.next)
    if left is not None:
        left._next = item_id
    else:
        self._first = item_id
    if right is not None:
        right._previous = item_id
    else:
        self._last = item_id
    item._previous = after
    item._next = before
    item.reposition(result.value)
    return Ok(item)


def check_place(
    item: LexicalItem[T],
    left: LexicalItem[T] | None,
    right: LexicalItem[T] | None,
    after: Hashable | None,
    before: Hashable | None,
) -> LexicalError | None:
    """Why the item can't go between these neighbors, ``None`` if it can.

    The adjacency is checked as if the item was already unlinked from its place: with both neighbors, ``after`` must
    be followed by ``before``; with only ``after``, it must be the last item; with only ``before``, the first one.
    """
    if left is None and right is None:
        return LexicalError.missing_neighbors(item.id)
    if item.id in (after, before):
        return LexicalError.self_neighbor(item.id)
    if left is not None:
        following = item.next if left.next == item.id else left.next
        adjacent = following == before
    else:
        assert right is not None
        preceding = item.previous if right.previous == item.id else right.previous
        adjacent = preceding is None
    return None if adjacent else LexicalError.not_adjacent(item.id, after, before)


def new_position(self: LexicalList[T], left: LexicalItem[T] | None, right: LexicalItem[T] | None) -> PositionResult:
    """The position between both neighbors, or right after or before the only one."""
    if left is not None and right is not None:
        return self._system.core(left.position, right.position)
    if left is not None:
        return self._system.next(left.position)
    assert right is not None
    return self._system.previous(right.position)
