"""Positions between two others: the port of the JavaScript ``integration-tests/staquia`` core specs."""

import pytest

from staquia import Ok, Position, SystemOverflowError, ThresholdReachedError
from tests.support.staquia import assert_before, forge, system


def test_staquia_core_between_adjacent() -> None:
    """Should generate a position strictly between two adjacent positions."""
    sut = system()
    start = sut.start().unwrap()
    following = sut.next(start).unwrap()
    core = sut.core(start, following).unwrap()
    assert_before(start, core)
    assert_before(core, following)


@pytest.mark.parametrize(
    "from_left",
    [
        pytest.param(False, id="narrow_from_right: Should keep the order while narrowing a gap from the right"),
        pytest.param(True, id="narrow_from_left: Should keep the order while narrowing a gap from the left"),
    ],
)
def test_staquia_core_narrow(from_left: bool) -> None:
    sut = system()
    left = sut.start().unwrap()
    right = sut.next(left).unwrap()
    for i in range(500):
        match sut.core(left, right):
            case Ok(core):
                assert_before(left, core)
                assert_before(core, right)
                if from_left:
                    left = core
                else:
                    right = core
            case result:
                assert isinstance(result.error, ThresholdReachedError | SystemOverflowError)
                assert i > 0
                return
    pytest.fail("The gap was narrowed 500 times without reaching the threshold.")


def test_staquia_core_failed_argument() -> None:
    """Should return the error of a failed result passed as an argument: unwrap raises it."""
    sut = system()
    failed = sut.next(forge("zzzz"))
    assert not failed.ok
    with pytest.raises(SystemOverflowError):
        sut.core(sut.start().unwrap(), failed.unwrap())


def test_staquia_core_argument_order() -> None:
    """Should generate the same position regardless of the arguments order."""
    sut = system()
    start = sut.start().unwrap()
    following: Position = sut.next(sut.next(start).unwrap()).unwrap()
    assert str(sut.core(start, following).unwrap()) == str(sut.core(following, start).unwrap())
