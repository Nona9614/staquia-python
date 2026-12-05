"""Helpers of the ``Staquia`` tests: the system of the JavaScript specs and the order assertions."""

from staquia import Err, Position, PositionError, Result, Staquia, SystemMismatchError, SystemOverflowError
from staquia.errors import InvalidCharacterError

ALPHABET = "!abcdefghijklmnopqrstuvwxyz"
DIGITS = "#0123456789"


def system() -> Staquia:
    """ln = 4, lz = 12 -> lmax = 16, threshold 0.15 -> 14."""
    return Staquia.create("!", "a", "z", 4, 12, 0.15)


def forge(string: str) -> Position:
    return system().forge(string).unwrap()


def assert_before(left: Position, right: Position) -> None:
    """``left`` is strictly before ``right`` both as strings (what a database sorts) and as positions."""
    assert str(left) < str(right)
    assert left < right
    assert right > left


def assert_overflow(result: Result[Position, PositionError]) -> None:
    assert isinstance(result, Err)
    assert isinstance(result.error, SystemOverflowError)


def assert_mismatch(result: Result[Position, PositionError]) -> None:
    assert isinstance(result, Err)
    assert isinstance(result.error, SystemMismatchError)


def assert_invalid(string: str, index: int) -> None:
    result = system().forge(string)
    assert isinstance(result, Err)
    assert isinstance(result.error, InvalidCharacterError)
    assert result.error.index == index


def assert_system(sut: Staquia, characters: str) -> None:
    """The system positions use only its characters and round-trip through ``forge``."""
    start = sut.start().unwrap()
    following = sut.next(start).unwrap()
    for position in (start, following, sut.core(start, following).unwrap()):
        string = str(position)
        assert set(string) <= set(characters)
        forged = sut.forge(string).unwrap()
        assert str(forged) == string
        assert forged == position
