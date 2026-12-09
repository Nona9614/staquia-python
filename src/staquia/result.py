"""The outcome of an operation that can fail: an ``Ok`` with a ``value``, or an ``Err`` with an ``error``.

The library returns its errors instead of raising them, so a warning like ``ThresholdReachedError`` can carry a
valid position. Check the result with ``match`` (or ``result.ok``) and handle the error. ``unwrap()`` returns the
value or raises the error without saying why it was not expected: keep it as a last resort, for scripts and tests.

``Ok`` and ``Err`` share the helpers of Rust's ``Result``, for what ``match`` says at length: ``map`` and ``map_err``
change the value or the error, ``and_then`` chains an operation that can fail and ``or_else`` recovers from an error,
``unwrap_or`` and ``unwrap_or_else`` give a fallback instead of raising, ``is_ok_and`` and ``is_err_and`` test a
condition, ``inspect`` and ``inspect_err`` read the value or the error. Each runs on its own side and returns the
other one as it is.

>>> from staquia.result import Err, Ok
>>> def half(number: int) -> Ok[int] | Err[ValueError]:
...     return Ok(number // 2) if number % 2 == 0 else Err(ValueError(f"{number} is odd"))
>>> match half(10):
...     case Ok(value):
...         print(value)
...     case Err(error):
...         print(error)
5
>>> result = half(3)
>>> if not result.ok:
...     print(result.error)
3 is odd
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Generic, Literal, NoReturn, Protocol, TypeVar, Union

T_co = TypeVar("T_co", covariant=True)
E_co = TypeVar("E_co", bound=Exception, covariant=True)
U = TypeVar("U")
F = TypeVar("F", bound=Exception)


class SupportsOk(Protocol):
    """Any result with an ``ok`` flag: what ``and_then`` and ``or_else`` accept from their function, so it may
    return the ``Ok`` and ``Err`` classes of your app as well as staquia's."""

    @property
    def ok(self) -> bool: ...


R = TypeVar("R", bound=SupportsOk)


@dataclass(frozen=True, slots=True)
class Ok(Generic[T_co]):
    """A successful result, with its ``value``.

    >>> result = Ok(5)
    >>> result.ok, result.value
    (True, 5)
    """

    value: T_co

    @property
    def ok(self) -> Literal[True]:
        """Always ``True``: the operation succeeded."""
        return True

    def unwrap(self) -> T_co:
        """The value.

        >>> Ok("mmmmm!").unwrap()
        'mmmmm!'
        """
        return self.value

    def unwrap_or(self, default: U) -> T_co | U:
        """The value; ``default`` on an ``Err``, without raising.

        >>> Ok(5).unwrap_or(0)
        5
        """
        return self.value

    def unwrap_or_else(self, default: Callable[[Any], U]) -> T_co | U:
        """The value; on an ``Err``, what ``default`` makes from the error."""
        return self.value

    def map(self, function: Callable[[T_co], U]) -> Ok[U]:
        """A new ``Ok`` with the value changed by ``function``; an ``Err`` stays as it is.

        >>> Ok(5).map(lambda value: value * 10)
        Ok(value=50)
        """
        return Ok(function(self.value))

    def map_err(self, function: Callable[[Any], Exception]) -> Ok[T_co]:
        """The same ``Ok``; on an ``Err``, a new ``Err`` with the error changed by ``function``."""
        return self

    def and_then(self, function: Callable[[T_co], R]) -> R:
        """The result of ``function`` called with the value: chains an operation that can fail. An ``Err`` stays as
        it is and ``function`` is not called.

        >>> Ok(5).and_then(lambda value: Ok(value + 1))
        Ok(value=6)
        """
        return function(self.value)

    def or_else(self, function: Callable[[Any], SupportsOk]) -> Ok[T_co]:
        """The same ``Ok``; on an ``Err``, the result of ``function`` called with the error."""
        return self

    def is_ok_and(self, predicate: Callable[[T_co], bool]) -> bool:
        """Whether ``predicate`` is true for the value; always ``False`` on an ``Err``."""
        return predicate(self.value)

    def is_err_and(self, predicate: Callable[[Any], bool]) -> Literal[False]:
        """Always ``False``; on an ``Err``, whether ``predicate`` is true for the error."""
        return False

    def inspect(self, function: Callable[[T_co], object]) -> Ok[T_co]:
        """Calls ``function`` with the value, like to log it, and returns the same ``Ok``."""
        function(self.value)
        return self

    def inspect_err(self, function: Callable[[Any], object]) -> Ok[T_co]:
        """The same ``Ok``; on an ``Err``, calls ``function`` with the error first."""
        return self

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True, slots=True)
class Err(Generic[E_co]):
    """A failed result, with its ``error``.

    Every error of the library is an exception, so ``unwrap()`` raises it; prefer handling it, ``unwrap()`` is a last
    resort for scripts and tests.

    >>> result = Err(ValueError("Something failed"))
    >>> result.ok, str(result.error)
    (False, 'Something failed')
    """

    error: E_co

    @property
    def ok(self) -> Literal[False]:
        """Always ``False``: the operation failed."""
        return False

    def unwrap(self) -> NoReturn:
        """Raises the error.

        >>> Err(KeyError("missing")).unwrap()
        Traceback (most recent call last):
            ...
        KeyError: 'missing'
        """
        raise self.error

    def unwrap_or(self, default: U) -> U:
        """``default``, without raising; the value on an ``Ok``.

        >>> Err(ValueError("odd")).unwrap_or(0)
        0
        """
        return default

    def unwrap_or_else(self, default: Callable[[E_co], U]) -> U:
        """What ``default`` makes from the error, without raising; the value on an ``Ok``."""
        return default(self.error)

    def map(self, function: Callable[[Any], object]) -> Err[E_co]:
        """The same ``Err``; on an ``Ok``, a new ``Ok`` with the value changed by ``function``."""
        return self

    def map_err(self, function: Callable[[E_co], F]) -> Err[F]:
        """A new ``Err`` with the error changed by ``function``, like into an error of your app; an ``Ok`` stays as
        it is.

        >>> Err(KeyError("id")).map_err(lambda error: LookupError(f"settings: {error}"))
        Err(error=LookupError("settings: 'id'"))
        """
        return Err(function(self.error))

    def and_then(self, function: Callable[[Any], SupportsOk]) -> Err[E_co]:
        """The same ``Err``, and ``function`` is not called; on an ``Ok``, the result of ``function``."""
        return self

    def or_else(self, function: Callable[[E_co], R]) -> R:
        """The result of ``function`` called with the error: recovers with an operation that can fail. An ``Ok``
        stays as it is and ``function`` is not called.

        >>> Err(ValueError("odd")).or_else(lambda error: Ok(0))
        Ok(value=0)
        """
        return function(self.error)

    def is_ok_and(self, predicate: Callable[[Any], bool]) -> Literal[False]:
        """Always ``False``; on an ``Ok``, whether ``predicate`` is true for the value."""
        return False

    def is_err_and(self, predicate: Callable[[E_co], bool]) -> bool:
        """Whether ``predicate`` is true for the error; always ``False`` on an ``Ok``.

        >>> Err(KeyError("id")).is_err_and(lambda error: isinstance(error, KeyError))
        True
        """
        return predicate(self.error)

    def inspect(self, function: Callable[[Any], object]) -> Err[E_co]:
        """The same ``Err``; on an ``Ok``, calls ``function`` with the value first."""
        return self

    def inspect_err(self, function: Callable[[E_co], object]) -> Err[E_co]:
        """Calls ``function`` with the error, like to log it, and returns the same ``Err``."""
        function(self.error)
        return self

    def __str__(self) -> str:
        return str(self.error)


Result = Union[Ok[T_co], Err[E_co]]  # noqa: UP007 - a generic alias needs Union before Python 3.12
"""``Ok[T] | Err[E]``: what every operation that can fail returns."""
