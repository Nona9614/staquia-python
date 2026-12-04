"""Python-only checks of the algorithms: they keep the class of the digits and don't change their arguments, and the
arithmetic matches Python's own integers."""

import random

import pytest

from staquia.aggregates.algorithms import add, after, before, between, divide, substract
from staquia.entities.digits import Digits
from tests.support.alphabet import BASE, SYSTEM, alpha, text


def value_of(number: Digits) -> int:
    return sum(number[i] * BASE**i for i in range(number.upper + 1))


def digits_of(value: int, size: int) -> Digits:
    digits = []
    for _ in range(size):
        value, digit = divmod(value, BASE)
        digits.append(digit)
    return Digits.from_digits(reversed(digits))


class Counted(Digits):
    """A custom digits class, the algorithms must create their numbers with it."""

    __slots__ = ()


def test_the_algorithms_create_numbers_of_the_same_class() -> None:
    left = Counted.from_digits([1, 2])
    right = Counted.from_digits([3, 4])
    assert type(between(SYSTEM, left, right, False)) is Counted
    assert type(after(SYSTEM, left, False)) is Counted
    assert type(add(SYSTEM, left, right)) is Counted


def test_the_arguments_are_not_changed() -> None:
    left, right = alpha("!!abz"), alpha("abzaa")
    between(SYSTEM, left, right, True)
    after(SYSTEM, left, True)
    before(SYSTEM, right, True)
    assert (text(left), text(right)) == ("!!abz", "abzaa")


@pytest.mark.parametrize("seed", range(20))
def test_the_arithmetic_matches_python_integers(seed: int) -> None:
    generator = random.Random(seed)
    left = generator.randrange(1, BASE**6)
    right = generator.randrange(1, BASE**6)
    assert value_of(add(SYSTEM, digits_of(left, 6), digits_of(right, 6))) == left + right
    difference, negative = substract(SYSTEM, digits_of(left, 6), digits_of(right, 6))
    assert (value_of(difference), negative) == (abs(left - right), left < right)
    assert value_of(after(SYSTEM, digits_of(left, 6), False)) == left + 1
    assert value_of(before(SYSTEM, digits_of(left, 6), False)) == left - 1
    divisor = generator.randrange(1, 1000)
    assert value_of(divide(SYSTEM, digits_of(left, 6), divisor)) == left // divisor
