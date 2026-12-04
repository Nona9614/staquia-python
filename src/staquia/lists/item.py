"""The values a ``LexicalList`` stores, and the items that wrap them."""

from __future__ import annotations

from collections.abc import Hashable
from typing import Generic, Protocol, TypeVar

from staquia.entities.position import Position


class Item(Protocol):
    """Any object with an ``id`` and a ``position`` attribute: a Django or SQLAlchemy model, a dataclass, a pydantic
    model...

    The list reads the ``id`` (any hashable value but ``None``) and writes the new position string into
    ``position``, the column to save.
    """

    @property
    def id(self) -> Hashable: ...

    position: str


T = TypeVar("T", bound=Item)
"""The class of the values of a list."""


class LexicalItem(Generic[T]):
    """A value of a ``LexicalList`` with its position and the ids of its neighbors.

    The list returns it from its operations (``append``, ``move``, ``get``, iterating...): ``value`` is your object
    (its ``position`` attribute is always ``str(item.position)``), and ``previous`` and ``next`` are the ids of the
    items around it. Only the list changes it.
    """

    __slots__ = ("_next", "_position", "_previous", "_value")

    def __init__(self, value: T, position: Position) -> None:
        self._value = value
        self._position = position
        self._previous: Hashable | None = None
        self._next: Hashable | None = None
        value.position = str(position)

    def reposition(self, position: Position) -> None:
        """Gives the item a new position, writing it into the value too."""
        self._value.position = str(position)
        self._position = position

    @property
    def id(self) -> Hashable:
        """The id of the value."""
        return self._value.id

    @property
    def value(self) -> T:
        """Your object."""
        return self._value

    @property
    def position(self) -> Position:
        """The position of the item."""
        return self._position

    @property
    def previous(self) -> Hashable | None:
        """The id of the item before it, ``None`` for the first one."""
        return self._previous

    @property
    def next(self) -> Hashable | None:
        """The id of the item after it, ``None`` for the last one."""
        return self._next

    def __repr__(self) -> str:
        return f"LexicalItem(id={self.id!r}, position={self._position!r})"
