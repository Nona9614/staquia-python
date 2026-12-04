"""The forger with noise."""

from __future__ import annotations

from staquia.aggregates import forger, noise
from staquia.aggregates.forger import PositionResult
from staquia.entities.position import Position
from staquia.errors.warning import CollisionRiskError, ThresholdReachedError
from staquia.protocols.system import NoisySystemLike
from staquia.result import Err, Ok


class NoisyForger:
    """Creates the new positions with random digits at their end, so two clients writing into the same gap at the
    same time get different positions."""

    __slots__ = ()

    @staticmethod
    def start(system: NoisySystemLike) -> PositionResult:
        return noise.jitter(system, forger.start(system))

    @staticmethod
    def next(system: NoisySystemLike, reference: Position) -> PositionResult:
        return noise.jitter(system, forger.next(system, reference))

    @staticmethod
    def previous(system: NoisySystemLike, reference: Position) -> PositionResult:
        return noise.jitter(system, forger.previous(system, reference))

    @staticmethod
    def core(system: NoisySystemLike, before: Position, after: Position) -> PositionResult:
        noisy = noise.jitter_between(system, before, after)
        if noisy is not None:
            return noisy
        # Not even one random digit fits: the deterministic position, as a collision risk
        exact = forger.core(system, before, after)
        match exact:
            case Ok(position) | Err(ThresholdReachedError(position)):
                assert isinstance(position, Position)
                return Err(CollisionRiskError(position, 0))
        return exact


NOISY = NoisyForger()
"""The only noisy forger: it has no state."""
