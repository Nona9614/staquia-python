"""The signature of the system that created a position."""

from __future__ import annotations

from dataclasses import dataclass

from staquia.aggregates import lexicon


@dataclass(frozen=True, slots=True)
class Signature:
    """The meaning of the digits of a system: its characters and the fixed length of ``N``.

    Systems with the same signature create compatible positions. The digits are the ``zero`` and either every
    character from ``first`` to ``last`` (a range), or the ``characters`` of a set (the zero followed by the digits,
    sorted by their code). A set that is a range is always stored as a range.

    >>> signature = Signature("!", "a", "z", 5)
    >>> signature.base, signature.middle()
    (27, 'm')
    >>> signature.code("c"), signature.character(3)
    (3, 'c')
    """

    zero: str
    first: str
    last: str
    ln: int
    characters: str | None = None

    @property
    def base(self) -> int:
        """The number of digits, the zero included."""
        return lexicon.base(self)

    middle = lexicon.middle
    code = lexicon.code
    character = lexicon.character
