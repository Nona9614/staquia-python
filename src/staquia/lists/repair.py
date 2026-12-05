"""Spacing again only the positions around an item."""

from __future__ import annotations

from collections.abc import Hashable
from typing import TYPE_CHECKING, Final

from staquia.aggregates import forger, spacer
from staquia.entities.position import Position
from staquia.errors.lexical import LexicalError
from staquia.lists.item import LexicalItem, T
from staquia.lists.sort import rebalance
from staquia.result import Err, Ok, Result

if TYPE_CHECKING:
    from staquia.lists.lexical_list import LexicalList

DEFAULT_REACH: Final = 8
"""The items on each side of the repaired one that ``repair`` spaces again first."""


def repair(
    self: LexicalList[T], item_id: Hashable, reach: int = DEFAULT_REACH
) -> Result[list[LexicalItem[T]], LexicalError]:
    """Spaces again the positions around an item, keeping the order: the answer to a gap that is full.

    The item and ``reach`` items on each side of it get positions spread evenly between the two items around them, at
    most two digits longer than ``N``; when they don't fit the reach is doubled. A window that reaches an end stacks
    its positions from the other side, one that covers the whole list is a ``rebalance``. All or nothing, and it
    returns only the affected items: the rows to save, in one transaction.
    """
    if item_id not in self._items:
        return Err(LexicalError.not_found(item_id))
    reach = max(reach, 0)
    while True:
        ids = window(self, item_id, reach)
        before = self._items[ids[0]].previous
        after = self._items[ids[-1]].next
        left = self._items[before].position if before is not None else None
        right = self._items[after].position if after is not None else None
        if left is None and right is None:
            match rebalance(self):
                case Ok((rebalanced, _)):
                    return Ok(rebalanced)
                case failed:
                    assert isinstance(failed, Err)
                    return failed
        positions = positions_between(self, left, right, len(ids))
        if positions is not None:
            break
        reach = max(reach * 2, 1)
    affected: list[LexicalItem[T]] = []
    for each, position in zip(ids, positions, strict=True):
        item = self._items[each]
        if item.position != position:
            item.reposition(position)
            affected.append(item)
    return Ok(affected)


def window(self: LexicalList[T], item_id: Hashable, reach: int) -> list[Hashable]:
    """The ids of the item and ``reach`` items on each side of it, in order."""

    def walk(forward: bool) -> list[Hashable]:
        ids: list[Hashable] = []
        current = self._items[item_id]
        while len(ids) < reach:
            neighbor = current.next if forward else current.previous
            if neighbor is None:
                break
            ids.append(neighbor)
            current = self._items[neighbor]
        return ids

    return [*reversed(walk(False)), item_id, *walk(True)]


def positions_between(
    self: LexicalList[T], left: Position | None, right: Position | None, count: int
) -> list[Position] | None:
    """``count`` positions between two others, or stacked from the one there is; ``None`` if they don't fit."""
    system = self._system.system
    if left is not None and right is not None:
        return spacer.spread(system, left, right, count)
    positions: list[Position] = []
    reference = left if left is not None else right
    assert reference is not None
    for _ in range(count):
        result = forger.next(system, reference) if left is not None else forger.previous(system, reference)
        if isinstance(result, Err):
            return None
        reference = result.value
        positions.append(reference)
    if left is None:
        positions.reverse()
    return positions
