"""Numbers written with the alphabet: ``!`` is ``0``, ``a`` is ``1`` and ``z`` is ``26`` (a base 27 system).

The Python version of the JavaScript ``AlphabeticalDigits`` and ``JsonDigits`` mocks and the Rust ``test_support``.
"""

from dataclasses import dataclass

from staquia.entities.digits import Digits
from staquia.entities.position import Position
from staquia.entities.signature import Signature

BASE = 27


@dataclass(frozen=True)
class Base:
    """A system for the algorithms, which only read its ``base``."""

    base: int


SYSTEM = Base(BASE)
"""The alphabet system of the tests."""


def codes(letters: str) -> list[int]:
    """The digits of these letters, in the same order."""
    return [0 if letter == "!" else ord(letter) - 96 for letter in letters]


def alpha(letters: str) -> Digits:
    """The number written with these letters, the most significant first."""
    return Digits.from_digits(codes(letters))


def text(number: Digits) -> str:
    """The letters of a number from its upper to its lower bound."""
    return "".join(letter(number[i]) for i in range(number.upper, number.lower - 1, -1))


def letter(digit: int) -> str:
    """The letter of a digit."""
    return "!" if digit == 0 else chr(digit + 96)


def from_map(digits: dict[int, int]) -> Digits:
    """The number with these digits by index, its bounds are the lowest and the highest index."""
    number = Digits()
    for key, value in digits.items():
        number[key] = value
    number.lower = min(digits)
    number.upper = max(digits)
    return number


def to_map(number: Digits) -> dict[int, int]:
    """The digits of a number by index, from its lower to its upper bound."""
    return {i: number[i] for i in range(number.lower, number.upper + 1)}


SIGNATURE = Signature("!", "a", "z", 4)
"""The alphabet with an ``N`` of 4 digits, the one of the JavaScript composer tests."""


def position(n: str, z: str, signature: Signature = SIGNATURE) -> Position:
    """The position written with these letters."""
    return Position.of(signature, codes(n), codes(z))
