"""The order of two positions. ``Position`` mounts it as its comparison operators and hash."""

from __future__ import annotations

from typing import Protocol


class Sections(Protocol):
    """A position split in its sections: ``N`` (the integer part) and ``Z`` (the fractional part)."""

    @property
    def n(self) -> tuple[int, ...]: ...

    @property
    def z(self) -> tuple[int, ...]: ...


def compare(left: Sections, right: Sections) -> int:
    """Compares two positions as numbers: ``-1``, ``0`` or ``1``.

    ``N`` is aligned by its least significant digit and ``Z`` by its most significant one, missing digits are zeroes.
    Positions of the same system compare exactly as their strings.
    """
    width = max(len(left.n), len(right.n))
    left_n = (0,) * (width - len(left.n)) + left.n
    right_n = (0,) * (width - len(right.n)) + right.n
    if left_n != right_n:
        return -1 if left_n < right_n else 1
    width = max(len(left.z), len(right.z))
    left_z = left.z + (0,) * (width - len(left.z))
    right_z = right.z + (0,) * (width - len(right.z))
    if left_z != right_z:
        return -1 if left_z < right_z else 1
    return 0


def significant(position: Sections) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """``N`` without its leading zeroes and ``Z`` without its trailing ones: equal positions have the same."""
    n = position.n
    start = next((i for i, digit in enumerate(n) if digit), len(n))
    z = position.z
    end = next((i + 1 for i in range(len(z) - 1, -1, -1) if z[i]), 0)
    return n[start:], z[:end]
