"""Spacing every position again, in a new order or in the same one."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from staquia.aggregates import forger, spacer
from staquia.errors.lexical import LexicalError
from staquia.lists.item import LexicalItem, T
from staquia.result import Err, Ok, Result

if TYPE_CHECKING:
    from staquia.lists.lexical_list import LexicalList


def sort(
    self: LexicalList[T], key: Callable[[T], Any] | None = None, reverse: bool = False
) -> Result[tuple[list[LexicalItem[T]], list[LexicalItem[T]]], LexicalError]:
    """Sorts the values by ``key`` (like ``list.sort``, stable) and stacks new positions from ``start``.

    Without a ``key`` the order doesn't change (``rebalance``). Every position is spaced again, so the affected items
    can be many: save them in one transaction. All or nothing: the room for every position is checked first.
    Returns the affected items and every item in the new order.
    """
    ids = [item.id for item in self]
    if not ids:
        return Ok(([], []))
    if key is not None:
        values = {item_id: self._items[item_id].value for item_id in ids}
        ids.sort(key=lambda item_id: key(values[item_id]), reverse=reverse)
    elif reverse:
        ids.reverse()
    system = self._system.system
    start = forger.start(system)
    if isinstance(start, Err):
        return Err(LexicalError.from_position(start.error))
    # Checked without creating every position at once: a list of millions of items would hold them twice
    if room := spacer.stack_room(system, len(ids)):
        return Err(LexicalError.from_position(room))
    affected: list[LexicalItem[T]] = []
    position = start.value
    for k, item_id in enumerate(ids):
        if k > 0:
            # Can't fail: stack_room verified that every next fits
            position = forger.next(system, position).unwrap()
        item = self._items[item_id]
        if item.position != position:
            item.reposition(position)
            affected.append(item)
        item._previous = ids[k - 1] if k > 0 else None
        item._next = ids[k + 1] if k + 1 < len(ids) else None
    self._first, self._last = ids[0], ids[-1]
    return Ok((affected, list(self)))


def rebalance(self: LexicalList[T]) -> Result[tuple[list[LexicalItem[T]], list[LexicalItem[T]]], LexicalError]:
    """Spaces every position again keeping the order: the full repair when the list is crowded."""
    return sort(self)
