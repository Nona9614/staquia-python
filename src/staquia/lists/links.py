"""The links between the items: adding at the ends, removing and clearing."""

from __future__ import annotations

from collections.abc import Hashable
from typing import TYPE_CHECKING

from staquia.errors.lexical import LexicalError
from staquia.lists.item import LexicalItem, T
from staquia.result import Err, Ok, Result

if TYPE_CHECKING:
    from staquia.lists.lexical_list import LexicalList


def unlink(self: LexicalList[T], previous: Hashable | None, after: Hashable | None) -> None:
    """Joins the neighbors of an item that leaves its place."""
    if previous is not None and previous in self._items:
        self._items[previous]._next = after
    else:
        self._first = after
    if after is not None and after in self._items:
        self._items[after]._previous = previous
    else:
        self._last = previous


def append(self: LexicalList[T], value: T) -> Result[LexicalItem[T], LexicalError]:
    """Adds a value at the end of the list, with the position after the last one (JavaScript ``push``).

    Only the new item gets a position: it is the row to insert.
    """
    item_id = value.id
    if item_id is None:
        return Err(LexicalError.invalid_id())
    if item_id in self._items:
        return Err(LexicalError.duplicate_id(item_id))
    tail = self.tail()
    if isinstance(tail, Err):
        return Err(LexicalError.from_position(tail.error, item_id))
    item = LexicalItem(value, tail.value)
    if self._last is not None:
        self._items[self._last]._next = item_id
        item._previous = self._last
    else:
        self._first = item_id
    self._last = item_id
    self._items[item_id] = item
    return Ok(item)


def appendleft(self: LexicalList[T], value: T) -> Result[LexicalItem[T], LexicalError]:
    """Adds a value at the start of the list, with the position before the first one (JavaScript ``unshift``)."""
    item_id = value.id
    if item_id is None:
        return Err(LexicalError.invalid_id())
    if item_id in self._items:
        return Err(LexicalError.duplicate_id(item_id))
    head = self.head()
    if isinstance(head, Err):
        return Err(LexicalError.from_position(head.error, item_id))
    item = LexicalItem(value, head.value)
    if self._first is not None:
        self._items[self._first]._previous = item_id
        item._next = self._first
    else:
        self._last = item_id
    self._first = item_id
    self._items[item_id] = item
    return Ok(item)


def remove(self: LexicalList[T], item_id: Hashable) -> Result[T, LexicalError]:
    """Removes an item and gives its value back. No other item changes: the row to delete is the only one."""
    item = self._items.pop(item_id, None)
    if item is None:
        return Err(LexicalError.not_found(item_id))
    unlink(self, item._previous, item._next)
    if self._selected == item_id:
        self._selected = None
    return Ok(item.value)


def clear(self: LexicalList[T]) -> None:
    """Removes every item."""
    self._items.clear()
    self._first = self._last = self._selected = None
