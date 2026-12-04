"""Why a system could not be created."""

from __future__ import annotations

from staquia.constants import MAX_LENGTH
from staquia.enums.noise import Noise
from staquia.errors.base import StaquiaError


class CreateError(StaquiaError, ValueError):
    """Raised when a system is created with an invalid configuration.

    The checks are cheap and run once, when the system is created, so every system that exists is valid. It is a
    ``ValueError`` too, like any other invalid argument in Python. The presets never raise it.

    >>> raise CreateError.length(0, 15)
    Traceback (most recent call last):
        ...
    staquia.errors.create.CreateError: The lengths must be ln >= 1, lz >= 1 and ln + lz <= 32 (got ln = 0, lz = 15).
    """

    @classmethod
    def order(cls, zero: str, first: str, last: str) -> CreateError:
        """The characters must be ``zero < first <= last``."""
        return cls(f"The characters must be zero < first <= last (got '{zero}', '{first}', '{last}').")

    @classmethod
    def character(cls, character: str) -> CreateError:
        """A character above ``U+FFFF``, or a range that includes the surrogates (``U+D800`` to ``U+DFFF``).

        JavaScript compares strings by UTF-16 units, so only these characters sort the same in every language.
        """
        return cls(
            f"The character U+{ord(character):04X} can't be used: use characters up to U+FFFF and leave the "
            "surrogates (U+D800 to U+DFFF) out of the range."
        )

    @classmethod
    def not_a_character(cls, value: str) -> CreateError:
        """The zero, first and last must be single characters."""
        return cls(f"The zero, first and last digits must be single characters (got {value!r}).")

    @classmethod
    def length(cls, ln: int, lz: int) -> CreateError:
        """``ln`` and ``lz`` must be at least 1 and ``ln + lz`` at most ``MAX_LENGTH``."""
        return cls(f"The lengths must be ln >= 1, lz >= 1 and ln + lz <= {MAX_LENGTH} (got ln = {ln}, lz = {lz}).")

    @classmethod
    def threshold(cls, factor: float) -> CreateError:
        """The threshold factor must be a number from 0 to 1."""
        return cls(f"The threshold factor must be from 0 to 1 (got {factor}).")

    @classmethod
    def few_characters(cls, count: int) -> CreateError:
        """A character set needs the zero and at least one digit."""
        return cls(f"A character set needs the zero and at least one digit (got {count} characters).")

    @classmethod
    def unsorted(cls, index: int) -> CreateError:
        """The characters of a set must be sorted by their code without repeating any."""
        return cls(
            "The characters of a set must be sorted by their code without repeating any "
            f"(the character at index {index} is not greater than the one before it)."
        )

    @classmethod
    def unknown_noise(cls, value: object) -> CreateError:
        """A noise that is not ``"off"``, ``"low"`` or ``"high"``."""
        return cls(f"The noise must be 'off', 'low' or 'high' (got {value!r}).")

    @classmethod
    def noise(cls, lz: int, noise: Noise) -> CreateError:
        """The noise doesn't leave 2 digits of ``lz`` for the order: ``lz`` must be at least ``noise.digits + 2``."""
        return cls(
            f"The noise '{noise}' takes {noise.digits} digits of lz, which must leave at least 2 for the order: "
            f"lz >= {noise.digits + 2} (got lz = {lz})."
        )
