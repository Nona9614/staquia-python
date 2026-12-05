"""Python-only behavior of Ok and Err: pattern matching, unwrap and immutability."""

import dataclasses

import pytest

from staquia import Err, Ok, Result


def divide(number: int, by: int) -> Result[int, ZeroDivisionError]:
    return Err(ZeroDivisionError("by zero")) if by == 0 else Ok(number // by)


def test_ok_holds_the_value() -> None:
    result = divide(10, 2)
    assert result.ok
    assert isinstance(result, Ok)
    assert result.value == 5
    assert result.unwrap() == 5
    assert str(result) == "5"


def test_err_holds_the_error() -> None:
    result = divide(10, 0)
    assert not result.ok
    assert isinstance(result, Err)
    assert isinstance(result.error, ZeroDivisionError)
    assert str(result) == "by zero"


def test_err_unwrap_raises_the_error() -> None:
    result = divide(10, 0)
    assert isinstance(result, Err)
    with pytest.raises(ZeroDivisionError, match="by zero") as raised:
        result.unwrap()
    assert raised.value is result.error


def test_results_work_with_match() -> None:
    def describe(result: Result[int, ZeroDivisionError]) -> str:
        match result:
            case Ok(value):
                return f"ok {value}"
            case Err(error):
                return f"err {error}"

    assert describe(divide(9, 3)) == "ok 3"
    assert describe(divide(9, 0)) == "err by zero"


def test_results_are_immutable_and_compare_by_value() -> None:
    result = Ok(1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.value = 2  # type: ignore[misc]
    assert Ok(1) == Ok(1)
    assert Ok(1) != Ok(2)
