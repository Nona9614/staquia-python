"""The checks of a position against a system."""

from __future__ import annotations

from staquia.entities.position import Position
from staquia.protocols.system import SystemLike


def has_overflow(system: SystemLike, position: Position) -> bool:
    """Whether the position is longer than the maximum length of the system."""
    return position.measured > system.lmax


def is_threshold_reached(system: SystemLike, position: Position) -> bool:
    """Whether the position reached the threshold length of the system."""
    return position.measured >= system.lthreshold


def owns(system: SystemLike, position: Position) -> bool:
    """Whether the position was created by a system with the same signature."""
    return position.signature == system.signature
