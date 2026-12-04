"""The ready to use systems: their characters, with the default lengths and low noise."""

from __future__ import annotations

from typing import Final

from staquia.entities.number_system import NumberSystem
from staquia.enums.noise import Noise

LN: Final = 5
LZ: Final = 20
THRESHOLD: Final = 0.15

ASCII: Final = "!#$%&()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]^_abcdefghijklmnopqrstuvwxyz{|}~"
"""The zero ``!`` and the printable ASCII from ``#`` to ``~`` without ``"``, ``'``, ``\\`` and the backtick: no
escaping in JSON, SQL, Python or JavaScript strings, or logs."""

URL_SAFE: Final = "-0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz"
"""The base64url characters, sorted by their code."""

BASE36: Final = "0123456789abcdefghijklmnopqrstuvwxyz"
"""Digits and lowercase letters, for case-insensitive collations."""


def default(ln: int, lz: int, threshold: float, noise: Noise | str) -> NumberSystem:
    """The zero ``!`` and the characters from ``°`` (U+00B0) to ``ұ`` (U+04B1): base 1027, the shortest positions."""
    return NumberSystem.from_range("!", "°", "ұ", ln=ln, lz=lz, threshold=threshold, noise=noise)


def alphabet(ln: int, lz: int, threshold: float, noise: Noise | str) -> NumberSystem:
    """The zero ``!`` and the letters from ``a`` to ``z``: base 27, the system of the documentation."""
    return NumberSystem.from_range("!", "a", "z", ln=ln, lz=lz, threshold=threshold, noise=noise)


def ascii(ln: int, lz: int, threshold: float, noise: Noise | str) -> NumberSystem:  # noqa: A001
    """The ``ASCII`` characters: base 90."""
    return NumberSystem.from_characters(ASCII, ln=ln, lz=lz, threshold=threshold, noise=noise)


def url_safe(ln: int, lz: int, threshold: float, noise: Noise | str) -> NumberSystem:
    """The ``URL_SAFE`` characters: base 64."""
    return NumberSystem.from_characters(URL_SAFE, ln=ln, lz=lz, threshold=threshold, noise=noise)


def base36(ln: int, lz: int, threshold: float, noise: Noise | str) -> NumberSystem:
    """The ``BASE36`` characters: base 36."""
    return NumberSystem.from_characters(BASE36, ln=ln, lz=lz, threshold=threshold, noise=noise)
