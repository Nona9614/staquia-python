"""What a system needs from a forger."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from staquia.aggregates.forger import PositionResult
    from staquia.entities.position import Position
    from staquia.protocols.system import NoisySystemLike


class Forger(Protocol):
    """Creates the new positions of a system: ``DeterministicForger``, or ``NoisyForger`` with random digits."""

    def start(self, system: NoisySystemLike, /) -> PositionResult: ...

    def next(self, system: NoisySystemLike, reference: Position, /) -> PositionResult: ...

    def previous(self, system: NoisySystemLike, reference: Position, /) -> PositionResult: ...

    def core(self, system: NoisySystemLike, before: Position, after: Position, /) -> PositionResult: ...
