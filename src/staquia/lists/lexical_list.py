"""A list that keeps the order of your values and their positions in sync."""

from __future__ import annotations

from collections.abc import Hashable, Iterator
from typing import Generic

from staquia.aggregates.forger import PositionResult
from staquia.entities.staquia import Staquia
from staquia.lists import links, relocate, replace
from staquia.lists import repair as repairing
from staquia.lists import sort as sorting
from staquia.lists.item import LexicalItem, T


class LexicalList(Generic[T]):
    """A list that keeps the order of your values and their positions in sync, as a doubly linked list of ids.

    It stores any object with an ``id`` and a ``position`` attribute. Every operation writes the new position into
    the changed values and returns them: in the usual case only one, the only row to save. Nothing raises: the
    operations return a ``Result``, and when one fails neither the list nor your values change.

    It behaves like a Python sequence of ``LexicalItem``: ``len(items)``, ``for item in items``,
    ``reversed(items)``, ``items[0]`` and ``items[-1]``; ``item_id in items`` and ``items.get(item_id)`` find an item
    by its id.

    >>> from dataclasses import dataclass
    >>> @dataclass
    ... class Task:
    ...     id: int
    ...     position: str = ""
    >>> items = LexicalList(Staquia.create("!", "a", "z", 5, 15, 0.15))
    >>> for task in (Task(1), Task(2), Task(3)):
    ...     added = items.append(task)
    ...     if not added.ok:
    ...         print(added.error)
    >>> moved = items.move(3, after=1, before=2)  # only task 3 changes
    >>> print(moved.value.value if moved.ok else moved.error)
    Task(id=3, position='mmmmmn')
    >>> [item.id for item in items]
    [1, 3, 2]
    """

    __slots__ = ("_first", "_items", "_last", "_selected", "_system")

    DEFAULT_REACH = repairing.DEFAULT_REACH

    def __init__(self, system: Staquia) -> None:
        self._system = system
        self._items: dict[Hashable, LexicalItem[T]] = {}
        self._first: Hashable | None = None
        self._last: Hashable | None = None
        self._selected: Hashable | None = None

    append = links.append
    appendleft = links.appendleft
    remove = links.remove
    clear = links.clear
    move = relocate.move
    set = replace.replace
    sort = sorting.sort
    rebalance = sorting.rebalance
    repair = repairing.repair

    @property
    def system(self) -> Staquia:
        """The system that creates the positions."""
        return self._system

    def head(self) -> PositionResult:
        """The position before the first item, the one ``appendleft`` gives (``start`` for an empty list)."""
        first = self.first
        return self._system.previous(first.position) if first is not None else self._system.start()

    def tail(self) -> PositionResult:
        """The position after the last item, the one ``append`` gives (``start`` for an empty list)."""
        last = self.last
        return self._system.next(last.position) if last is not None else self._system.start()

    @property
    def first(self) -> LexicalItem[T] | None:
        """The first item, ``None`` for an empty list."""
        return None if self._first is None else self._items[self._first]

    @property
    def last(self) -> LexicalItem[T] | None:
        """The last item, ``None`` for an empty list."""
        return None if self._last is None else self._items[self._last]

    @property
    def selected(self) -> LexicalItem[T] | None:
        """The selected item, for user interfaces: set an id to select it, ``None`` to deselect.

        Selecting an id that is not in the list deselects, and removing the selected item too.
        """
        return None if self._selected is None else self._items.get(self._selected)

    @selected.setter
    def selected(self, item_id: Hashable | None) -> None:
        self._selected = item_id if item_id in self._items else None

    def get(self, item_id: Hashable) -> LexicalItem[T] | None:
        """The item with this id, ``None`` if there is none (like ``dict.get``)."""
        return self._items.get(item_id)

    def __contains__(self, item_id: object) -> bool:
        return item_id in self._items

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[LexicalItem[T]]:
        current = self._first
        for _ in range(len(self._items)):
            if current is None:
                return
            item = self._items[current]
            yield item
            current = item.next

    def __reversed__(self) -> Iterator[LexicalItem[T]]:
        current = self._last
        for _ in range(len(self._items)):
            if current is None:
                return
            item = self._items[current]
            yield item
            current = item.previous

    def __getitem__(self, index: int) -> LexicalItem[T]:
        """The item at this index, also negative ones from the end. It walks the list: ``O(n)``."""
        size = len(self._items)
        if not -size <= index < size:
            raise IndexError("LexicalList index out of range")
        if index < 0:
            index += size
        items = iter(self) if index < size / 2 else reversed(self)
        steps = index if index < size / 2 else size - 1 - index
        for _ in range(steps):
            next(items)
        return next(items)

    def __repr__(self) -> str:
        return f"LexicalList({list(self)!r})"
