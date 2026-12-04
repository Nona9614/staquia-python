"""Replays ``tests/fixtures/positions.tsv``: every position the JavaScript library created, Python must create the
same string (or the same error)."""

from functools import cache

from staquia.entities.number_system import NumberSystem
from staquia.entities.position import Position
from staquia.errors import (
    InvalidCharacterError,
    PositionError,
    SystemMismatchError,
    SystemOverflowError,
    ThresholdReachedError,
)
from staquia.result import Ok, Result
from tests.conftest import fixture_rows


def preset(characters: str) -> NumberSystem:
    """A preset of the fixtures: its characters with ln = 5, lz = 20 and a threshold of 0.15, without noise."""
    return NumberSystem.from_characters(characters, ln=5, lz=20, threshold=0.15)


@cache
def system(index: str) -> NumberSystem:
    """The systems of ``tests/fixtures/shared.ts``, by index."""
    match int(index):
        case 0:
            return NumberSystem.from_range("!", "a", "z", ln=5, lz=15, threshold=0.15)
        case 1:
            return NumberSystem.from_range("!", "a", "z", ln=4, lz=12, threshold=0.15)
        case 2:
            return NumberSystem.from_range("!", "°", "ұ", ln=5, lz=15, threshold=0.15)
        case 3:
            return NumberSystem.from_range("!", "a", "z", ln=2, lz=3, threshold=0.15)
        case 4:
            return NumberSystem.from_range("0", "1", "9", ln=3, lz=6, threshold=0.3)
        case 5:
            return NumberSystem.from_range("!", "a", "c", ln=3, lz=8, threshold=0.1)
        case 6:
            return NumberSystem.from_range("!", "a", "z", ln=1, lz=31, threshold=0)
        case 7:  # ascii()
            ascii_set = "".join(chr(c) for c in range(0x23, 0x7F) if chr(c) not in "'\\`")
            return preset("!" + ascii_set)
        case 8:  # url_safe()
            return preset("-0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz")
        case 9:  # base36()
            return preset("0123456789abcdefghijklmnopqrstuvwxyz")
        case 10:
            return NumberSystem.from_characters("0bcdfghjklmnpqrstvwxyz", ln=3, lz=8, threshold=0.1)
    raise AssertionError(index)


def encode(result: Result[Position, PositionError]) -> str:
    """The position string, or the kind of error, like the JavaScript ``encode``."""
    if isinstance(result, Ok):
        return str(result.value)
    match result.error:
        case ThresholdReachedError(position):
            return f"!threshold:{position}"
        case SystemOverflowError():
            return "!overflow"
        case InvalidCharacterError(_, index):
            return f"!invalid:{index}"
        case SystemMismatchError():
            return "!mismatch"
    raise AssertionError(result.error)


def parse(sut: NumberSystem, string: str) -> Position:
    """A recorded position, also when it reached the threshold (it is still valid)."""
    match sut.forge(string):
        case Ok(position):
            return position
        case result:
            assert isinstance(result.error, ThresholdReachedError)
            assert isinstance(result.error.position, Position)
            return result.error.position


def replay(index: str, operation: str, a: str, b: str) -> Result[Position, PositionError]:
    sut = system(index)
    match operation:
        case "start":
            return sut.start()
        case "forge":
            return sut.forge(a)
        case "next":
            return sut.next(parse(sut, a))
        case "previous":
            return sut.previous(parse(sut, a))
        case "core":
            return sut.core(parse(sut, a), parse(sut, b))
        case "from":
            return sut.from_digits(int(digit) for digit in a.split(","))
        case "mismatch":
            return sut.core(parse(sut, a), system(b).start().unwrap())
    raise AssertionError(operation)


def test_positions_match_javascript() -> None:
    failures = []
    total = 0
    for number, (index, operation, a, b, expected) in enumerate(fixture_rows("positions.tsv"), 1):
        total += 1
        actual = encode(replay(index, operation, a, b))
        if actual != expected:
            failures.append(f"line {number}: system {index} {operation}({a!r}, {b!r}) = {actual!r}, JS {expected!r}")
    assert not failures, f"{len(failures)} of {total} differ:\n" + "\n".join(failures[:20])
    assert total > 30_000
