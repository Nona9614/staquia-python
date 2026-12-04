"""Lexicographic positions for lists users reorder: move an item, save one row.

The same positions as the JavaScript library ``staquia`` and the Rust crate ``staquia``.
"""

from staquia.aggregates.noise.random import noise_seed
from staquia.entities.position import Position
from staquia.entities.staquia import Staquia
from staquia.enums import Direction, Noise
from staquia.errors import (
    CollisionRiskError,
    CreateError,
    InvalidCharacterError,
    LexicalError,
    LexicalErrorKind,
    PositionError,
    StaquiaError,
    SystemMismatchError,
    SystemOverflowError,
    ThresholdReachedError,
)
from staquia.lists.item import Item, LexicalItem
from staquia.lists.lexical_list import LexicalList
from staquia.result import Err, Ok, Result

__version__ = "0.1.0"

__all__ = [
    "CollisionRiskError",
    "CreateError",
    "Direction",
    "Err",
    "InvalidCharacterError",
    "Item",
    "LexicalError",
    "LexicalErrorKind",
    "LexicalItem",
    "LexicalList",
    "Noise",
    "Ok",
    "Position",
    "PositionError",
    "Result",
    "Staquia",
    "StaquiaError",
    "SystemMismatchError",
    "SystemOverflowError",
    "ThresholdReachedError",
    "noise_seed",
]
