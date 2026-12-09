"""Python-only behavior of Ok and Err: pattern matching, unwrap and immutability."""

import dataclasses
from typing import Literal, NoReturn

import pytest

from staquia import Err, Ok, Result, Staquia, SystemOverflowError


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


def never(_: object) -> NoReturn:
    """Fails the test when a helper calls its function on the wrong side."""
    raise AssertionError("called on the wrong side")


def test_map_and_map_err_change_their_own_side() -> None:
    assert divide(10, 2).map(lambda value: value * 10) == Ok(50)
    failed = divide(10, 0)
    assert failed.map(never) is failed
    assert divide(10, 2).map_err(never) == Ok(5)
    changed = divide(10, 0).map_err(lambda error: ValueError(f"settings: {error}"))
    assert isinstance(changed, Err)
    assert str(changed.error) == "settings: by zero"


def test_and_then_chains_and_or_else_recovers() -> None:
    assert divide(20, 2).and_then(lambda value: divide(value, 5)) == Ok(2)
    assert isinstance(divide(20, 2).and_then(lambda value: divide(value, 0)), Err)
    failed = divide(20, 0)
    assert failed.and_then(never) is failed
    assert divide(20, 0).or_else(lambda error: Ok(-1)) == Ok(-1)
    assert divide(20, 2).or_else(never) == Ok(10)
    system = Staquia.alphabet(noise="off")
    assert system.start().and_then(system.next).map(str).unwrap_or("") == "mmmmn!"


def test_unwrap_or_and_unwrap_or_else_never_raise() -> None:
    assert divide(10, 2).unwrap_or(0) == 5
    assert divide(10, 0).unwrap_or(0) == 0
    assert divide(10, 2).unwrap_or_else(never) == 5
    assert divide(10, 0).unwrap_or_else(lambda error: len(str(error))) == 7


def test_is_ok_and_and_is_err_and_test_their_own_side() -> None:
    assert divide(10, 2).is_ok_and(lambda value: value == 5)
    assert not divide(10, 2).is_ok_and(lambda value: value == 6)
    assert not divide(10, 0).is_ok_and(never)
    assert divide(10, 0).is_err_and(lambda error: isinstance(error, ZeroDivisionError))
    assert not divide(10, 2).is_err_and(never)
    system = Staquia.create("!", "a", "z", 4, 12, 0.15)
    last = system.forge("zzzz").unwrap()
    assert system.next(last).is_err_and(lambda error: isinstance(error, SystemOverflowError))


def test_inspect_and_inspect_err_return_the_same_result() -> None:
    seen: list[object] = []
    ok, err = divide(10, 2), divide(10, 0)
    assert ok.inspect(seen.append).inspect_err(never) is ok
    assert err.inspect(never).inspect_err(seen.append) is err
    assert isinstance(err, Err)
    assert seen == [5, err.error]


@dataclasses.dataclass(frozen=True)
class AppOk:
    """The ``Ok`` of an app, written apart from staquia: it only shares the ``ok`` flag."""

    value: int

    @property
    def ok(self) -> Literal[True]:
        return True


def test_and_then_and_or_else_accept_the_result_of_an_app() -> None:
    chained = divide(10, 2).and_then(lambda value: AppOk(value * 10))
    assert isinstance(chained, AppOk)
    assert chained.value == 50
    recovered = divide(10, 0).or_else(lambda error: AppOk(len(str(error))))
    assert isinstance(recovered, AppOk)
    assert recovered.value == 7
