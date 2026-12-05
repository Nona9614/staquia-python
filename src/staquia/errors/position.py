"""The errors of the position functions that leave no position to use."""

from __future__ import annotations

from staquia.enums.direction import Direction
from staquia.errors.base import StaquiaError
from staquia.protocols.position import PositionLike

DIGITS = "the zero or a character from first to last"


class PositionError(StaquiaError):
    """Any error of the position functions (``start``, ``next``, ``previous``, ``core``, ``forge``).

    Match its subclasses to know which one it is: ``SystemOverflowError``, ``ThresholdReachedError``,
    ``CollisionRiskError``, ``SystemMismatchError`` or ``InvalidCharacterError``. ``position`` is the position
    the error is about, ``None`` only for an ``InvalidCharacterError``.
    """

    @property
    def position(self) -> PositionLike | None:
        """The position the error is about, ``None`` only for an ``InvalidCharacterError``."""
        return None


class SystemOverflowError(PositionError):
    """There is no valid position to create, the positions must be spaced again (``LexicalList.repair``).

    - The new position would be longer than the max length ``ln + lz`` of the system (``direction`` is ``None``).
      ``position`` is the position that caused it, up to the first digit beyond the limit, and ``length`` its full
      length.
    - ``next`` was asked for an ``N`` that is already the last value, or ``previous`` for one that is already the
      first value (``direction`` tells which). ``position`` is the reference position.

    >>> error = SystemOverflowError("zzzzz!", length=6, limit=20, direction=Direction.NEXT)
    >>> print(error)
    The position "zzzzz!" has no next value as its 'n' section is already the last value of the system.
    """

    __match_args__ = ("position", "length", "limit", "direction")

    _position: PositionLike

    @property
    def position(self) -> PositionLike:
        """The position the error is about."""
        return self._position

    def __init__(self, position: PositionLike, length: int, limit: int, direction: Direction | None = None) -> None:
        if direction is None:
            cut = "..." if length > len(position) else ""
            message = (
                f"The position \"{position}{cut}\" caused an overflow as its length '{length}' is bigger than the "
                f"allowed system length '{limit}'."
            )
        else:
            edge = "last" if direction is Direction.NEXT else "first"
            message = (
                f"The position \"{position}\" has no {direction} value as its 'n' section is already the {edge} "
                "value of the system."
            )
        super().__init__(message)
        self._position = position
        self.length = length
        self.limit = limit
        self.direction = direction


class SystemMismatchError(PositionError):
    """The position was created by a system with a different configuration (``zero``, ``first``, ``last`` or ``ln``).

    Each configuration gives the digits a different meaning, so mixing them would create invalid positions. Systems
    with the same configuration share positions.

    >>> print(SystemMismatchError("#####!"))
    The position "#####!" was created by a system with a different configuration, positions of different systems \
can't be mixed.
    """

    __match_args__ = ("position",)

    _position: PositionLike

    @property
    def position(self) -> PositionLike:
        """The position the error is about."""
        return self._position

    def __init__(self, position: PositionLike) -> None:
        super().__init__(
            f'The position "{position}" was created by a system with a different configuration, positions of '
            "different systems can't be mixed."
        )
        self._position = position


class InvalidCharacterError(PositionError):
    """The string has a character that is not a digit of the system.

    Check positions coming from outside (an API, a form) with ``forge`` before storing them. ``index`` is the index of
    the first invalid character, ``digits`` describes the digits of the system.

    >>> error = InvalidCharacterError("abC", 2)
    >>> error.character
    'C'
    >>> print(error)
    The character 'C' at index 2 of "abC" is not a digit of the system (the zero or a character from first to last).
    """

    __match_args__ = ("string", "index")

    def __init__(self, string: str, index: int, digits: str = DIGITS) -> None:
        super().__init__(
            f"The character '{string[index]}' at index {index} of \"{string}\" is not a digit of the system ({digits})."
        )
        self.string = string
        self.index = index

    @property
    def character(self) -> str:
        """The invalid character."""
        return self.string[self.index]
