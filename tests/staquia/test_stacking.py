"""next, previous and the edges of N: the port of the JavaScript ``integration-tests/staquia`` stacking specs."""

import pytest

from staquia import Ok, SystemOverflowError
from tests.support.staquia import assert_before, assert_overflow, forge, system


def test_staquia_next_is_increasing() -> None:
    """Should generate strictly increasing positions with next."""
    sut = system()
    position = sut.start().unwrap()
    for _ in range(100):
        following = sut.next(position).unwrap()
        assert_before(position, following)
        position = following


def test_staquia_previous_is_decreasing() -> None:
    """Should generate strictly decreasing positions with previous."""
    sut = system()
    position = sut.start().unwrap()
    for _ in range(100):
        preceding = sut.previous(position).unwrap()
        assert_before(preceding, position)
        position = preceding


def test_staquia_next_previous_round_trip() -> None:
    """Should return to the same position when going next and then previous."""
    sut = system()
    start = sut.start().unwrap()
    assert sut.previous(sut.next(start).unwrap()).unwrap() == start
    assert sut.next(sut.previous(start).unwrap()).unwrap() == start


@pytest.mark.parametrize(
    ("string", "expected"), [("!!!a", "!!!b!"), ("!!ab", "!!ac!"), ("!!!z", "!!a!!"), ("!abc", "!abd!")]
)
def test_staquia_next_keeps_leading_zeroes(string: str, expected: str) -> None:
    assert str(system().next(forge(string)).unwrap()) == expected


@pytest.mark.parametrize(
    ("string", "expected"), [("!!ab", "!!aa!"), ("!!a!", "!!!z!"), ("!!!b", "!!!a!"), ("a!!!", "!zzz!")]
)
def test_staquia_previous_keeps_leading_zeroes(string: str, expected: str) -> None:
    assert str(system().previous(forge(string)).unwrap()) == expected


def test_staquia_n_edges_reachable() -> None:
    """Should reach the last and first values of N without errors."""
    assert str(system().next(forge("zzzy")).unwrap()) == "zzzz!"
    assert str(system().previous(forge("!!!a")).unwrap()) == "!!!!!"


@pytest.mark.parametrize("string", ["zzzz", "zzzzm"])
def test_staquia_next_overflow(string: str) -> None:
    """Should fail with an overflow when going next from the last value of N."""
    assert_overflow(system().next(forge(string)))


@pytest.mark.parametrize("string", ["!!!!", "!!!!a"])
def test_staquia_previous_overflow(string: str) -> None:
    """Should fail with an overflow when going previous from the first value of N."""
    assert_overflow(system().previous(forge(string)))


@pytest.mark.parametrize(
    ("start", "forward", "edge"),
    [
        pytest.param("zzyr", True, "zzzz!", id="next_walk_to_end: Should never wrap around walking next"),
        pytest.param("!!ah", False, "!!!!!", id="previous_walk_to_start: Should never wrap around walking previous"),
    ],
)
def test_staquia_walk_to_the_edge(start: str, forward: bool, edge: str) -> None:
    sut = system()
    position = forge(start)
    for _ in range(100):
        match sut.next(position) if forward else sut.previous(position):
            case Ok(step):
                assert_before(*((position, step) if forward else (step, position)))
                position = step
            case result:
                assert isinstance(result.error, SystemOverflowError)
                assert str(position) == edge
                return
    pytest.fail("The edge of N was never reached.")
