"""The outcome of an operation that can fail: an ``Ok`` with a ``value``, or an ``Err`` with an ``error``.

The library returns its errors instead of raising them, so a warning like ``ThresholdReachedError`` can carry a
valid position. Check the result with ``match`` (or ``result.ok``) and handle the error. ``unwrap()`` returns the
value or raises the error without saying why it was not expected: keep it as a last resort, for scripts and tests.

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

from dataclasses import dataclass
from typing import Generic, Literal, NoReturn, TypeVar, Union

T_co = TypeVar("T_co", covariant=True)
E_co = TypeVar("E_co", bound=Exception, covariant=True)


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

    def __str__(self) -> str:
        return str(self.error)


Result = Union[Ok[T_co], Err[E_co]]  # noqa: UP007 - a generic alias needs Union before Python 3.12
"""``Ok[T] | Err[E]``: what every operation that can fail returns."""
