"""The forger without noise."""

from __future__ import annotations

from staquia.aggregates import forger


class DeterministicForger:
    """Creates the new positions without noise: the same neighbors always give the same position."""

    __slots__ = ()

    start = staticmethod(forger.start)
    next = staticmethod(forger.next)
    previous = staticmethod(forger.previous)
    core = staticmethod(forger.core)


DETERMINISTIC = DeterministicForger()
"""The only deterministic forger: it has no state."""
