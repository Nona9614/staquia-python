"""The checks and the derived values of a system configuration, run once when a system is created."""

from __future__ import annotations

import math

from staquia.constants import MAX_LENGTH
from staquia.enums.noise import Noise
from staquia.errors.create import CreateError

# The characters must be up to U+FFFF and never the surrogates, so every language compares them in the same order
BMP_END = 0xFFFF
SURROGATES = (0xD800, 0xDFFF)


def verify_characters(*characters: str) -> None:
    """Every character must be a single character up to ``U+FFFF`` and not a surrogate.

    Python strings can hold lone surrogates (Rust and JavaScript characters can't), so they are rejected here too.
    """
    for character in characters:
        if len(character) != 1:
            raise CreateError.not_a_character(character)
        if ord(character) > BMP_END or SURROGATES[0] <= ord(character) <= SURROGATES[1]:
            raise CreateError.character(character)


def range_characters(zero: str, first: str, last: str) -> tuple[str, str, str, None]:
    """The characters of a range: the ``zero`` and every character from ``first`` to ``last``."""
    verify_characters(zero, first, last)
    if not zero < first <= last:
        raise CreateError.order(zero, first, last)
    if ord(first) <= SURROGATES[1] and ord(last) >= SURROGATES[0]:
        raise CreateError.character(last)
    return zero, first, last, None


def set_characters(characters: str) -> tuple[str, str, str, str | None]:
    """The characters of a set: the zero followed by every digit, sorted by their code.

    A set whose digits are consecutive is stored as that range (the last item is ``None``), so its positions are
    compatible with the range's.
    """
    if len(characters) < 2:
        raise CreateError.few_characters(len(characters))
    consecutive = True
    for index in range(1, len(characters)):
        if characters[index] <= characters[index - 1]:
            raise CreateError.unsorted(index)
        consecutive = consecutive and (index == 1 or ord(characters[index]) == ord(characters[index - 1]) + 1)
    verify_characters(*characters)
    zero, first, last = characters[0], characters[1], characters[-1]
    return zero, first, last, None if consecutive else characters


def threshold_length(ln: int, lz: int, threshold: float) -> int:
    """Checks the lengths and returns the length that reaches the threshold, ``ceil((1 - threshold) * lmax)``."""
    if ln < 1 or lz < 1 or ln + lz > MAX_LENGTH:
        raise CreateError.length(ln, lz)
    if not 0 <= threshold <= 1:
        raise CreateError.threshold(threshold)
    return math.ceil((1 - threshold) * (ln + lz))


def noise_level(lz: int, noise: Noise | str) -> Noise:
    """The noise of a system: its digits are taken from ``lz``, which must leave 2 for the order."""
    try:
        level = Noise(noise)
    except ValueError:
        raise CreateError.unknown_noise(noise) from None
    if level is not Noise.OFF and lz < level.digits + 2:
        raise CreateError.noise(lz, level)
    return level
