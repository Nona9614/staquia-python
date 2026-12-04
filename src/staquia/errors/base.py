"""The base class of every error of the library."""

from __future__ import annotations

from typing import Any


class StaquiaError(Exception):
    """Any error of the library: catch it to handle them all.

    The errors are returned inside an ``Err`` (match it with ``case Err(StaquiaError())``) and keep the data that
    explains them as attributes. They can be pickled, so they can travel between processes (a Celery task, a process
    pool) with their attributes.
    """

    def __reduce__(self) -> tuple[Any, ...]:
        # Exception pickles as cls(*args), which doesn't match the constructors of the subclasses: rebuild the
        # exception from its message and attributes instead
        return _restore, (type(self), self.args, self.__dict__)


def _restore(cls: type[StaquiaError], args: tuple[Any, ...], attributes: dict[str, Any]) -> StaquiaError:
    error = cls.__new__(cls, *args)
    error.args = args
    error.__dict__.update(attributes)
    return error
