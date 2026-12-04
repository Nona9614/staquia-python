"""How many random digits end every new position."""

from __future__ import annotations

from enum import Enum


class Noise(str, Enum):
    """How many random digits end every new position: ``OFF`` (none), ``LOW`` (1) or ``HIGH`` (2).

    When two clients move an item into the same gap at the same time, without noise both get the same position (and
    the unique constraint of the database rejects one). With noise they get different strings, so both writes succeed
    and the two items keep an arbitrary but stable order. The odds that two positions created at the same time
    collide are about ``1 / (base**(r - 1) * (base - 1))`` with ``r`` digits: 1 in about a million for the default
    system with ``HIGH``.

    The digits are taken from ``lz``, which must leave at least 2 digits for the order (``lz >= digits + 2``). Only
    the positions created by ``start``, ``next``, ``previous`` and ``core`` are noisy: spacing them again
    (``rebalance``, ``sort``, ``set``, ``repair``) is always deterministic.

    It is also a ``str``, so the plain strings ``"off"``, ``"low"`` and ``"high"`` work everywhere a ``Noise`` does:

    >>> Noise.HIGH == "high"
    True
    >>> Noise("low").digits
    1
    >>> str(Noise.OFF)
    'off'
    """

    OFF = "off"
    LOW = "low"
    HIGH = "high"

    @property
    def digits(self) -> int:
        """The random digits at the end of every new position: 0, 1 or 2."""
        if self is Noise.HIGH:
            return 2
        if self is Noise.LOW:
            return 1
        return 0

    def __str__(self) -> str:
        return self.value
