"""The functions that create positions: the ones of the deterministic forger, also used by the noisy one before it
adds the random digits."""

from __future__ import annotations

from collections.abc import Iterable

from staquia.aggregates import algorithms, lexicon
from staquia.aggregates.composer import raw
from staquia.entities.digits import Digits
from staquia.entities.position import Position
from staquia.enums.direction import Direction
from staquia.errors.position import InvalidCharacterError, PositionError, SystemMismatchError, SystemOverflowError
from staquia.errors.warning import ThresholdReachedError
from staquia.protocols.system import SystemLike
from staquia.result import Err, Ok, Result

PositionResult = Result[Position, PositionError]


def n_of(position: Position) -> Digits:
    """The ``N`` section of a position as a number."""
    return Digits.from_digits(position.n)


def result(system: SystemLike, length: int, digits: tuple[int, ...]) -> PositionResult:
    """The position with these digits and measured length: an overflow above ``lmax``, a threshold warning from
    ``lthreshold``."""
    position = Position(system.signature, digits, length)
    if length > system.lmax:
        cut = Position(system.signature, digits[: system.lmax + 1], length)
        return Err(SystemOverflowError(cut, length, system.lmax))
    if length >= system.lthreshold:
        return Err(ThresholdReachedError(position, length, system.lthreshold))
    return Ok(position)


def verify(system: SystemLike, position: Position) -> SystemMismatchError | None:
    """The error of a position of another system: its digits mean something else."""
    return None if position.signature == system.signature else SystemMismatchError(position)


def compose(system: SystemLike, number: Digits) -> PositionResult:
    """The position of a number of the algorithms (JavaScript ``from``)."""
    length = max(number.upper - number.lower + 1, 0)
    ln = system.signature.ln
    n = Digits()
    n.upper = ln - 1
    z = Digits()
    if length > ln:
        offset = number.upper - n.upper
        for i in range(ln - 1, -1, -1):
            n[i] = number[i + offset]
        remaining = offset - number.lower
        z.upper = remaining - 1
        for k in range(remaining):
            z[remaining - 1 - k] = number[offset - 1 - k]
    elif length == ln:
        for i in range(number.upper, number.lower - 1, -1):
            n[i] = number[i]
    else:
        offset = ln - length
        for i in range(ln - 1, offset - 1, -1):
            n[i] = number[i - offset]
    digits = tuple(n[i] for i in range(ln - 1, -1, -1)) + tuple(z[i] for i in range(z.upper, -1, -1))
    return result(system, length, digits)


def from_digits(system: SystemLike, digits: Iterable[int]) -> PositionResult:
    """The position of its digits, ``N`` followed by ``Z``, the most significant first."""
    values = tuple(digits)
    signature = system.signature
    for index, digit in enumerate(values):
        if not 0 <= digit < system.base:
            string = "".join(signature.character(d) if 0 <= d < system.base else "�" for d in values)
            return Err(InvalidCharacterError(string, index, lexicon.describe(signature)))
    if len(values) > system.lmax:
        cut = Position(signature, values[: system.lmax + 1], len(values))
        return Err(SystemOverflowError(cut, len(values), system.lmax))
    return compose(system, Digits.from_digits(values))


def forge(system: SystemLike, string: str) -> PositionResult:
    """The position of a string, checking that every character is a digit of the system."""
    signature = system.signature
    codes: list[int] = []
    for index, character in enumerate(string):
        code = signature.code(character)
        if code is None:
            return Err(InvalidCharacterError(string, index, lexicon.describe(signature)))
        codes.append(code)
    ln = signature.ln
    if len(codes) > ln:
        return result(system, len(codes), tuple(codes))
    # N is completed with zeroes to the right, Z is a single zero
    return result(system, len(codes), (*codes, *(0,) * (ln - len(codes)), 0))


def start(system: SystemLike) -> PositionResult:
    """The first position of a list: the middle digit repeated in the whole ``N``."""
    signature = system.signature
    middle = signature.code(signature.middle()) or 0
    return result(system, signature.ln, (*(middle,) * signature.ln, 0))


def next(system: SystemLike, reference: Position) -> PositionResult:  # noqa: A001 - the name of the operation
    """The position right after another: ``N + 1``."""
    if mismatch := verify(system, reference):
        return Err(mismatch)
    # N has a fixed size, so its leading zeroes must be kept (no trim)
    after = algorithms.after(system, n_of(reference), False)
    # A carry beyond the fixed N size means N was already the last value
    if after.upper >= system.signature.ln:
        return Err(SystemOverflowError(reference, len(reference), system.lmax, Direction.NEXT))
    return compose(system, after)


def previous(system: SystemLike, reference: Position) -> PositionResult:
    """The position right before another: ``N - 1``."""
    if mismatch := verify(system, reference):
        return Err(mismatch)
    if not any(reference.n):
        return Err(SystemOverflowError(reference, len(reference), system.lmax, Direction.PREVIOUS))
    return compose(system, algorithms.before(system, n_of(reference), False))


def core(system: SystemLike, before: Position, after: Position) -> PositionResult:
    """A position between two others, in either order: the room of ``N`` first, then ``Z``."""
    if mismatch := verify(system, before) or verify(system, after):
        return Err(mismatch)
    if before > after:
        before, after = after, before
    # Not enough room in N (a difference below 2): use the Z section
    difference, _ = algorithms.substract(system, n_of(before), n_of(after))
    if difference.upper == 0 and difference[0] < 2:
        number = algorithms.diverge(system, raw(before), raw(after))
    else:
        number = algorithms.between(system, n_of(before), n_of(after), True)
    return compose(system, number)
