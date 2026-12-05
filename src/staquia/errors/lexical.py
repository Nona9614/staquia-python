"""Why a ``LexicalList`` operation failed."""

from __future__ import annotations

from collections.abc import Hashable
from enum import Enum

from staquia.errors.base import StaquiaError
from staquia.errors.position import PositionError


class LexicalErrorKind(str, Enum):
    """Why a ``LexicalList`` operation failed, the ``kind`` of a ``LexicalError``.

    - ``NOT_FOUND``: the item, or a neighbor passed to ``move``, is not in the list.
    - ``NOT_ADJACENT``: the neighbors passed to ``move`` are not next to each other, or one is the item itself.
    - ``POSITION``: a position could not be created (threshold or overflow), is empty or invalid, or ``move`` got no
      neighbor to create it from.
    - ``INVALID_ID``: an item whose id is ``None``.
    - ``DUPLICATE_ID``: an item with an id that is already in the list.
    - ``NOT_ORDERED``: ``set`` received items that are not sorted by position.

    It is also a ``str``: ``error.kind == "not-found"`` works too.
    """

    NOT_FOUND = "not-found"
    NOT_ADJACENT = "not-adjacent"
    POSITION = "position"
    INVALID_ID = "invalid-id"
    DUPLICATE_ID = "duplicate-id"
    NOT_ORDERED = "not-ordered"

    def __str__(self) -> str:
        return self.value


class LexicalError(StaquiaError):
    """A ``LexicalList`` operation failed: ``kind`` tells why and ``id`` is the item that caused it, if any.

    When an operation returns an error, neither the list nor your objects were changed, so it is safe to fix the cause
    and try again. When a position caused it, the ``PositionError`` is its ``__cause__``, like ``raise ... from``.

    >>> error = LexicalError.not_found(9)
    >>> error.kind, error.id
    (<LexicalErrorKind.NOT_FOUND: 'not-found'>, 9)
    >>> error.kind == "not-found"
    True
    """

    __match_args__ = ("kind", "id")

    def __init__(self, message: str, kind: LexicalErrorKind, item_id: Hashable | None = None) -> None:
        super().__init__(message)
        self.kind = kind
        self.id = item_id

    @classmethod
    def from_position(cls, error: PositionError, item_id: Hashable | None = None) -> LexicalError:
        """A position could not be created; ``error`` becomes the ``__cause__``."""
        lexical = cls(str(error), LexicalErrorKind.POSITION, item_id)
        lexical.__cause__ = error
        return lexical

    @classmethod
    def not_found(cls, item_id: Hashable | None) -> LexicalError:
        """There is no item with this id."""
        return cls(f"The item was not found using the id {item_id!r}.", LexicalErrorKind.NOT_FOUND, item_id)

    @classmethod
    def duplicate_id(cls, item_id: Hashable) -> LexicalError:
        """The id is already in the list."""
        return cls(f"The item id {item_id!r} already exists in the list.", LexicalErrorKind.DUPLICATE_ID, item_id)

    @classmethod
    def invalid_id(cls) -> LexicalError:
        """The item id is ``None``."""
        return cls("The item id can't be None.", LexicalErrorKind.INVALID_ID)

    @classmethod
    def missing_neighbors(cls, item_id: Hashable) -> LexicalError:
        """``move`` received no neighbor, so there is no position to create (``POSITION``, like JavaScript)."""
        return cls(
            f"At least the item before or after must be provided to move the item (id: {item_id!r}).",
            LexicalErrorKind.POSITION,
            item_id,
        )

    @classmethod
    def self_neighbor(cls, item_id: Hashable) -> LexicalError:
        """``move`` received the item itself as a neighbor."""
        return cls(f"The item (id: {item_id!r}) can't be moved next to itself.", LexicalErrorKind.NOT_ADJACENT, item_id)

    @classmethod
    def not_adjacent(cls, item_id: Hashable, after: Hashable | None, before: Hashable | None) -> LexicalError:
        """The neighbors given to ``move`` are not next to each other (with one neighbor: it is not an end)."""
        if after is not None and before is not None:
            message = f"The item before (id: {after!r}) and the item after (id: {before!r}) are not adjacent."
        elif after is not None:
            message = f"The item before (id: {after!r}) is not the last item, an item after must be provided."
        else:
            message = f"The item after (id: {before!r}) is not the first item, an item before must be provided."
        return cls(message, LexicalErrorKind.NOT_ADJACENT, item_id)

    @classmethod
    def invalid_position(cls, item_id: Hashable, position: str, reason: PositionError | None) -> LexicalError:
        """``set`` received an item without a valid position; ``reason`` (if any) becomes the ``__cause__``."""
        why = "The position is empty." if reason is None else str(reason)
        error = cls(
            f"The item (id: {item_id!r}) has the invalid position {position!r}. {why} Use untrusted=True to repair it.",
            LexicalErrorKind.POSITION,
            item_id,
        )
        error.__cause__ = reason
        return error

    @classmethod
    def not_ordered(
        cls, index: int, previous_id: Hashable, previous: str, item_id: Hashable, position: str
    ) -> LexicalError:
        """``set`` received positions that are not in ascending order."""
        return cls(
            f"The positions are not in ascending order (index {index}: id {item_id!r} {position!r} is not after "
            f"id {previous_id!r} {previous!r}). Check that the database compares positions byte by byte "
            f'(Postgres: COLLATE "C"); if the rows really are unsorted, use untrusted=True to sort and repair them.',
            LexicalErrorKind.NOT_ORDERED,
            item_id,
        )
