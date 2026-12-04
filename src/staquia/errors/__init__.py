"""Errors returned inside an ``Err``; every one is an exception, so it can be raised and caught like any other."""

from staquia.errors.base import StaquiaError
from staquia.errors.create import CreateError
from staquia.errors.lexical import LexicalError, LexicalErrorKind
from staquia.errors.position import InvalidCharacterError, PositionError, SystemMismatchError, SystemOverflowError
from staquia.errors.warning import CollisionRiskError, ThresholdReachedError

__all__ = [
    "CollisionRiskError",
    "CreateError",
    "InvalidCharacterError",
    "LexicalError",
    "LexicalErrorKind",
    "PositionError",
    "StaquiaError",
    "SystemMismatchError",
    "SystemOverflowError",
    "ThresholdReachedError",
]
