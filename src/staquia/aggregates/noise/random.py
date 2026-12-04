"""The random source of the noise: SplitMix64, the same generator as JavaScript and Rust.

Every thread has its own state, seeded from the operating system the first time it draws a digit, so you never need
to seed it. ``noise_seed(42)`` gives the same digits on every run (in tests), and the same seed gives the same
positions in every language.
"""

from __future__ import annotations

import os
import secrets
import threading

MASK = (1 << 64) - 1
GAMMA = 0x9E37_79B9_7F4A_7C15
MIX_1 = 0xBF58_476D_1CE4_E5B9
MIX_2 = 0x94D0_49BB_1331_11EB
TWO_TO_53 = float(1 << 53)

_local = threading.local()


def noise_seed(seed: int | None = None) -> None:
    """Seeds the noise of the current thread: the same seed gives the same random digits.

    Without a seed it takes a new one from the operating system. Never give every client the same seed (a constant
    or the clock), or they all draw the same digits.

    >>> from staquia.aggregates.noise.random import random
    >>> noise_seed(0)
    >>> round(random(), 4)
    0.8833
    """
    _local.state = secrets.randbits(64) if seed is None else seed & MASK


def random() -> float:
    """The next number of the current thread, from 0 (included) to 1 (excluded)."""
    try:
        state: int = _local.state
    except AttributeError:
        state = secrets.randbits(64)
    state = (state + GAMMA) & MASK
    _local.state = state
    z = ((state ^ (state >> 30)) * MIX_1) & MASK
    z = ((z ^ (z >> 27)) * MIX_2) & MASK
    z ^= z >> 31
    return (z >> 11) / TWO_TO_53


# A forked process (gunicorn, Celery and multiprocessing workers) starts with a copy of the parent's state: every
# worker would draw the same digits, so each child takes a new seed
if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=noise_seed)
