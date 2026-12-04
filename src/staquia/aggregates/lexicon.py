"""The characters of a system and their digits. ``Signature`` mounts them as its methods."""

from __future__ import annotations

from typing import Protocol


class Characters(Protocol):
    """The characters of a system: the ``zero`` and every character from ``first`` to ``last``, or the
    ``characters`` of a set (the zero followed by the digits, sorted by their code)."""

    @property
    def zero(self) -> str: ...

    @property
    def first(self) -> str: ...

    @property
    def last(self) -> str: ...

    @property
    def characters(self) -> str | None: ...


def base(signature: Characters) -> int:
    """The number of digits, the zero included."""
    if signature.characters is not None:
        return len(signature.characters)
    return ord(signature.last) - ord(signature.first) + 2


def middle(signature: Characters) -> str:
    """The character of the middle digit, the one repeated by ``start``."""
    if signature.characters is not None:
        # The middle digit of 1..base - 1, the same digit the range formula gives
        return signature.characters[-(-(base(signature) - 1) // 2)]
    return chr(-(-(ord(signature.last) + ord(signature.first) - 1) // 2))


def code(signature: Characters, character: str) -> int | None:
    """The digit of a character, ``None`` if it is not a digit of the system."""
    if signature.characters is not None:
        digit = signature.characters.find(character) if len(character) == 1 else -1
        return None if digit < 0 else digit
    if character == signature.zero:
        return 0
    if signature.first <= character <= signature.last and len(character) == 1:
        return ord(character) - ord(signature.first) + 1
    return None


def character(signature: Characters, digit: int) -> str:
    """The character of a digit; a digit past the end of a set gives the replacement character ``U+FFFD``."""
    if signature.characters is not None:
        return signature.characters[digit] if 0 <= digit < len(signature.characters) else "�"
    if digit == 0:
        return signature.zero
    return chr(ord(signature.first) + digit - 1)


def describe(signature: Characters) -> str:
    """The digits of a system in words, for the error messages."""
    if signature.characters is not None:
        return f'one of the characters "{signature.characters}"'
    return f"the zero '{signature.zero}' or a character from '{signature.first}' to '{signature.last}'"
