"""The port of the JavaScript ``tests/specs/integration-tests/composer.test.ts`` (``reduce``) and
``tests/specs/integration-tests/forger/`` (9 tests), with the names of the Rust ``aggregates/forger/tests.rs``."""

import pytest

from staquia.aggregates.forger import compose, forge
from staquia.entities.digits import Digits
from staquia.entities.number_system import NumberSystem
from staquia.entities.position import Position
from staquia.errors import SystemOverflowError, ThresholdReachedError
from tests.support.alphabet import alpha, letter

# The JavaScript AlphabeticalSystem mock: ln = 4, lz = 12, lmax = 16, lthreshold = 14
SYSTEM = NumberSystem.from_range("!", "a", "z", ln=4, lz=12, threshold=0.15)


def letters(digits: tuple[int, ...]) -> str:
    return "".join(letter(digit) for digit in digits)


def assert_sections(position: Position, n: str, z: str) -> None:
    assert (letters(position.n), letters(position.z)) == (n, z)


def reduce(number: Digits) -> str:
    """The characters of a number with the system characters (JavaScript ``reduce``)."""
    return "".join(SYSTEM.signature.character(number[i]) for i in range(number.upper, number.lower - 1, -1))


@pytest.mark.parametrize(
    "letters_",
    [
        pytest.param("ldix", id="reduce_short_digits: Should transform the digits to their string values"),
        pytest.param("ldixjvep", id="reduce_long_digits: Should transform the long digits to their string values"),
    ],
)
def test_reduce(letters_: str) -> None:
    assert reduce(alpha(letters_)) == letters_


@pytest.mark.parametrize(
    ("string", "n", "z"),
    [
        pytest.param("nux", "nux!", "!", id="from_small_string: Should forge a position from a string smaller than ln"),
        pytest.param("kofeqc", "kofe", "qc", id="from_bigger_string: Should forge from a string bigger than ln"),
        pytest.param("rjld", "rjld", "!", id="n_length_string: Should forge a position from a string with length ln"),
    ],
)
def test_forge(string: str, n: str, z: str) -> None:
    assert_sections(forge(SYSTEM, string).unwrap(), n, z)


@pytest.mark.parametrize(
    ("number", "n", "z"),
    [
        pytest.param("ozv", "ozv!", "!", id="shorter_than_n_number: Should transform a number shorter than N"),
        pytest.param("ozvx", "ozvx", "!", id="equal_to_n_number: Should transform a number equal to N length"),
        pytest.param("ozvxklwqr", "ozvx", "klwqr", id="bigger_than_n_number: Should transform a number bigger than N"),
    ],
)
def test_from(number: str, n: str, z: str) -> None:
    assert_sections(compose(SYSTEM, alpha(number)).unwrap(), n, z)


def test_from_dangerous_number() -> None:
    """Should mark the number as a threshold reached warning."""
    error = compose(SYSTEM, alpha("ozvx!klwqrbvdj")).error  # type: ignore[union-attr]
    assert isinstance(error, ThresholdReachedError)
    assert (error.length, error.threshold) == (14, 14)
    assert isinstance(error.position, Position)
    assert_sections(error.position, "ozvx", "!klwqrbvdj")


def test_from_overflowed_number() -> None:
    """Should mark the number as an overflow, with the position that caused it."""
    error = compose(SYSTEM, alpha("ozvx!klwqrbvdjeyh")).error  # type: ignore[union-attr]
    assert isinstance(error, SystemOverflowError)
    assert (error.length, error.limit) == (17, 16)
    assert isinstance(error.position, Position)
    assert_sections(error.position, "ozvx", "!klwqrbvdjeyh")


def test_from_number_with_lower_bound() -> None:
    """Should parse a number with lower bound."""
    number = Digits()
    for index, digit in [(3, 1), (2, 2), (1, 3), (0, 4), (-1, 5), (-2, 6)]:
        number[index] = digit
    number.upper, number.lower = 3, -2
    assert_sections(compose(SYSTEM, number).unwrap(), "abcd", "ef")
