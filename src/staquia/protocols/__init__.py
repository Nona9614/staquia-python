"""Contracts shared by several types (forgers, randomizers, list items), checked structurally."""

from staquia.protocols.digits import DigitsLike
from staquia.protocols.position import PositionLike

__all__ = ["DigitsLike", "PositionLike"]
