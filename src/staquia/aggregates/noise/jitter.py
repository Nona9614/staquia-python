"""The random digits at the end of the new positions of a system with noise, used by its noisy forger.

The random digits only ever go into ``Z``, after the digits of the deterministic position.
"""

from __future__ import annotations

from staquia.aggregates import algorithms, forger
from staquia.aggregates.composer import ceil, floor
from staquia.aggregates.forger import PositionResult
from staquia.aggregates.noise.random import random
from staquia.aggregates.number.compare import compare
from staquia.entities.digits import Digits
from staquia.entities.position import Position
from staquia.errors.warning import CollisionRiskError, ThresholdReachedError
from staquia.protocols.system import NoisySystemLike
from staquia.result import Err, Ok


def pollute(system: NoisySystemLike, z: Digits) -> Digits:
    """``Z`` followed by the random digits that fit in ``lz`` (up to ``lr``).

    The last random digit is never the zero, so a position never ends with it: a position and the same one ending
    with zeroes are different strings but equal positions.
    """
    count = min(system.lr, max(system.lz - len(z), 0))
    polluted = z.copy()
    polluted.extend(count)
    # From the most significant random digit to the last one
    for n in range(count - 1, -1, -1):
        last = n == 0
        choices = system.base - 1 if last else system.base
        # random() * choices could round up to choices when random() is very close to 1
        digit = min(int(random() * choices), choices - 1)
        polluted[n] = digit + 1 if last else digit
    return polluted


def assemble(system: NoisySystemLike, n: Digits, z: Digits) -> PositionResult:
    """The position with this ``N`` and this deterministic ``Z``, polluted.

    When the random digits don't fit whole the position is returned inside a ``CollisionRiskError``.
    """
    polluted = pollute(system, z)
    count = len(polluted) - len(z)
    ln = system.signature.ln
    digits = tuple(n[i] for i in range(ln - 1, -1, -1))
    digits += tuple(polluted[i] for i in range(polluted.upper, polluted.lower - 1, -1))
    result = forger.result(system, ln + len(polluted), digits)
    if count == system.lr:
        return result
    match result:
        case Ok(position) | Err(ThresholdReachedError(position)):
            return Err(CollisionRiskError(position, count))
    return result


def jitter(system: NoisySystemLike, exact: PositionResult) -> PositionResult:
    """A stacked position (``start``, ``next``, ``previous``) with its ``Z`` replaced by the random digits.

    Its ``N`` doesn't change, and the zero that ends a stacked position becomes the noise.
    """
    match exact:
        case Ok(position) | Err(ThresholdReachedError(position)):
            assert isinstance(position, Position)
            return assemble(system, Digits.from_digits(position.n), Digits.from_digits(()))
    return exact


def jitter_between(system: NoisySystemLike, before: Position, after: Position) -> PositionResult | None:
    """A position between two others that ends with the random digits (the noisy ``core``).

    ``None`` when not even one random digit fits: the noisy forger then uses the deterministic position. The
    deterministic part ``U`` is the shortest integer of ``width`` digits (from ``ln``) whose suffixes are all between
    both positions: from the ``ceil`` of ``before`` to the ``floor`` of ``after`` (excluded). ``U`` is the middle of
    that range, so it is never the start of ``after``, and any random digits after it keep the order of the strings.
    """
    if mismatch := forger.verify(system, before) or forger.verify(system, after):
        return Err(mismatch)
    low, high = (after, before) if before > after else (before, after)
    ln = system.signature.ln
    # At least one random digit must fit: width < lmax
    for width in range(ln, system.lmax):
        first = ceil(system, low, width)
        end = floor(high, width)
        if compare(end, first) <= 0:
            continue
        middle = algorithms.between(system, first, end, True)
        # Rounded down when the middle is not exact: still before the end
        if middle.lower < 0:
            del middle[-1]
            middle.lower = 0
        if middle.upper < width - 1:
            middle.expand(width - 1 - middle.upper)
        # N is the first ln digits, the deterministic Z the rest
        n = middle.copy()
        n.shrink(width - ln)
        z = middle.copy()
        if width > ln:
            for _ in range(ln):
                z.pop()
        else:
            z = Digits.from_digits(())
        return assemble(system, n, z)
    return None


def is_collision_risk(system: NoisySystemLike, position: Position) -> bool:
    """Whether the random digits can't fit whole after this position: its measured length is above ``ln + lu``.

    Always ``False`` without noise (``lu = lz``).
    """
    return position.measured > system.signature.ln + system.lu
