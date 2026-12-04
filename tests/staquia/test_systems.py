"""Other systems and the overflow and threshold checks: the port of the JavaScript ``integration-tests/staquia``
system specs."""

import pytest

from staquia import Ok, Position, Staquia, SystemOverflowError, ThresholdReachedError
from staquia.errors import CreateError
from tests.support.staquia import ALPHABET, DIGITS, assert_mismatch, assert_system, system


def test_staquia_systems_independent() -> None:
    """Should print each system positions with its own characters."""
    alphabet = Staquia.create("!", "a", "z", 4, 12, 0.15)
    digits = Staquia.create("#", "0", "9", 4, 12, 0.15)
    before = str(alphabet.start().unwrap())
    assert_system(alphabet, ALPHABET)
    assert_system(digits, DIGITS)
    # Creating more systems after must not change the previous ones
    with pytest.raises(CreateError):
        Staquia.create("~", "A", "Z", 3, 8, 0.15)
    Staquia.default()
    assert_system(alphabet, ALPHABET)
    assert_system(digits, DIGITS)
    assert str(alphabet.start().unwrap()) == before


def test_staquia_systems_existing_position() -> None:
    """Should keep printing an existing position the same after creating other systems."""
    position = Staquia.create("!", "a", "z", 4, 12, 0.15).forge("abcd").unwrap()
    Staquia.default()
    assert str(position) == "abcd!"
    assert f"{position}" == "abcd!"


def test_staquia_systems_base_untouched() -> None:
    """Should not modify the shared Position class: positions of different systems never affect each other."""
    alphabet = Staquia.create("!", "a", "z", 4, 12, 0.15)
    digits = Staquia.create("#", "0", "9", 4, 12, 0.15)
    assert [str(alphabet.start().unwrap()), str(digits.start().unwrap())] == ["mmmm!", "4444#"]


def test_staquia_systems_instance_of() -> None:
    """Should create positions that are instances of Position."""
    position = system().start().unwrap()
    assert isinstance(position, Position)
    assert repr(position) == 'Position("mmmm!")'
    assert len(position) == 5


def test_staquia_systems_same_configuration() -> None:
    """Should accept positions from another system with the same configuration."""
    first = Staquia.create("!", "a", "z", 4, 12, 0.15)
    second = Staquia.create("!", "a", "z", 4, 12, 0.15)
    start = first.start().unwrap()
    assert str(second.next(start).unwrap()) == "mmmn!"
    assert str(second.previous(start).unwrap()) == "mmml!"
    second.core(start, second.next(start).unwrap()).unwrap()
    Staquia.default().next(Staquia.default().start().unwrap()).unwrap()


def test_staquia_systems_mismatch() -> None:
    """Should reject positions from a system with a different configuration."""
    alphabet = Staquia.create("!", "a", "z", 4, 12, 0.15)
    digits = Staquia.create("#", "0", "9", 4, 12, 0.15)
    longer = Staquia.create("!", "a", "z", 5, 12, 0.15)
    own = alphabet.start().unwrap()
    foreign = digits.start().unwrap()
    assert_mismatch(alphabet.next(foreign))
    assert_mismatch(alphabet.previous(foreign))
    assert_mismatch(alphabet.core(own, foreign))
    assert_mismatch(alphabet.core(foreign, own))
    # The same characters with a different n length give the digits another meaning
    assert_mismatch(longer.next(own))


@pytest.mark.parametrize("length", [13, 14, 15, 16, 17])
def test_staquia_sync_checks_agree_with_errors(length: int) -> None:
    """Should agree with the errors returned by forge at every length boundary."""
    sut = system()
    string = "mmmm" + "a" * (length - 4)
    match sut.forge(string):
        case Ok(position):
            assert not sut.has_overflow(position)
            assert not sut.is_threshold_reached(position)
        case result if isinstance(result.error, ThresholdReachedError):
            assert isinstance(result.error.position, Position)
            assert not sut.has_overflow(result.error.position)
            assert sut.is_threshold_reached(result.error.position)
        case result:
            error = result.error
            assert isinstance(error, SystemOverflowError)
            assert (error.length, error.limit) == (length, 16)
            assert str(error.position) == string
            assert isinstance(error.position, Position)
            assert sut.has_overflow(error.position)


def test_staquia_sync_checks_measure_like_creation() -> None:
    """Should measure the length like the functions that create the positions."""
    # lmax = 6 and lthreshold = 6: "mmmmm!" is created as 5 digits, the zero that completes it doesn't count
    tight = Staquia.create("!", "a", "z", 5, 1, 0.0)
    start = tight.start().unwrap()
    assert str(start) == "mmmmm!"
    assert not tight.is_threshold_reached(start)
    assert not tight.has_overflow(start)
    # lthreshold = 3: "ab" has 2 characters, below the threshold
    half = Staquia.create("!", "a", "z", 5, 1, 0.5)
    short = half.forge("ab").unwrap()
    assert str(short) == "ab!!!!"
    assert not half.is_threshold_reached(short)
    # The start position (5 digits) reaches it, and the check agrees with the error
    error = half.start().error  # type: ignore[union-attr]
    assert isinstance(error, ThresholdReachedError)
    assert isinstance(error.position, Position)
    assert half.is_threshold_reached(error.position)
