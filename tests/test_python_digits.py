"""Python-only behavior of Digits: the container and comparison protocols."""

import copy

import pytest

from staquia.entities.digits import CAPACITY, OFFSET, Digits
from tests.support.alphabet import alpha, text


def test_a_digit_never_set_is_zero() -> None:
    number = Digits()
    assert number[5] == 0
    assert number[-OFFSET - 10] == 0


def test_digits_are_updated_in_place() -> None:
    number = alpha("abc")
    number[0] += 1
    del number[2]
    assert text(number) == "!bd"


def test_writing_a_zero_outside_the_capacity_is_ignored() -> None:
    number = Digits()
    number[CAPACITY] = 0
    with pytest.raises(AssertionError, match="out of the capacity"):
        number[CAPACITY] = 1


def test_an_empty_number_is_falsy() -> None:
    number = Digits()
    number.upper = -1
    assert len(number) == 0
    assert not number
    assert alpha("a")


def test_fractional_zeroes_do_not_count() -> None:
    number = alpha("ab")
    fractional = alpha("ab!")
    fractional.lower, fractional.upper = -1, 1
    for i in range(-1, 2):
        fractional[i] = [0, 2, 1][i + 1]
    assert number == fractional


def test_digits_are_not_hashable_and_copy_is_deep() -> None:
    number = alpha("abc")
    with pytest.raises(TypeError):
        hash(number)
    duplicate = copy.copy(number)
    duplicate[0] = 9
    assert text(number) == "abc"


def test_comparing_with_another_type_is_not_equal() -> None:
    assert alpha("a") != "a"


def test_is_zero() -> None:
    assert alpha("!").is_zero()
    assert not alpha("!a").is_zero()
