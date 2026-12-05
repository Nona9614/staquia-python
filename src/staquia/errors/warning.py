"""The errors of the position functions that still carry a valid position: warnings to space the list again."""

from __future__ import annotations

from staquia.errors.position import PositionError
from staquia.protocols.position import PositionLike


class ThresholdReachedError(PositionError):
    """A new position **reached** the threshold length of the system: an early warning before the overflow.

    The position is still valid and comes inside the error (``error.position``), so it can be used, but it is time
    to space the positions again (``LexicalList.repair``).

    >>> error = ThresholdReachedError("mmmmmmmmmmmmmmmmm", length=17, threshold=17)
    >>> match error:
    ...     case ThresholdReachedError(position):
    ...         print(position)  # still valid: use it, and repair soon
    mmmmmmmmmmmmmmmmm
    """

    __match_args__ = ("position", "length", "threshold")

    _position: PositionLike

    @property
    def position(self) -> PositionLike:
        """The position the error is about."""
        return self._position

    def __init__(self, position: PositionLike, length: int, threshold: int) -> None:
        super().__init__(f"The position \"{position}\" with '{length}' reached the threshold '{threshold}'.")
        self._position = position
        self.length = length
        self.threshold = threshold


class CollisionRiskError(PositionError):
    """The random digits of the noise don't fit whole in ``ln + lz``.

    The position is valid and keeps the order, but with only ``random`` random digits, so it is more likely to be
    equal to a position created at the same time by another client. Like ``ThresholdReachedError`` it is a warning:
    space the positions again (``LexicalList.repair``).

    >>> print(CollisionRiskError("mmmmnq", random=1))
    The position "mmmmnq" only has room for 1 of its random digits, so it is more likely to collide with a position \
created at the same time.
    """

    __match_args__ = ("position", "random")

    _position: PositionLike

    @property
    def position(self) -> PositionLike:
        """The position the error is about."""
        return self._position

    def __init__(self, position: PositionLike, random: int) -> None:
        super().__init__(
            f'The position "{position}" only has room for {random} of its random digits, so it is more likely to '
            "collide with a position created at the same time."
        )
        self._position = position
        self.random = random
