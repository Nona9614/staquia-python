"""The entry point of the library: a number system and its positions."""

from __future__ import annotations

from staquia.aggregates import presets
from staquia.aggregates.forger import PositionResult
from staquia.entities.number_system import NumberSystem
from staquia.entities.position import Position
from staquia.enums.noise import Noise
from staquia.errors.position import SystemOverflowError


class Staquia:
    """A number system: the digits of its positions and their lengths. It creates and checks positions.

    Pick a preset (``default``, ``alphabet``, ``ascii``, ``url_safe``, ``base36``) or define your own digits with
    ``create`` or ``from_characters``. An invalid configuration raises ``CreateError``; the presets never do. Every
    method that creates a position returns a ``Result``, with the position or the reason it could not be created.

    >>> from staquia import Ok
    >>> system = Staquia.alphabet(noise="off")
    >>> match system.start():
    ...     case Ok(start):
    ...         print(start)
    mmmmm!
    >>> match system.next(start):
    ...     case Ok(following):
    ...         core = system.core(start, following)
    ...         print(core.value if core.ok else core.error)
    mmmmmn
    """

    __slots__ = ("_system",)

    def __init__(self, system: NumberSystem) -> None:
        self._system = system

    @classmethod
    def create(
        cls, zero: str, first: str, last: str, ln: int, lz: int, threshold: float, *, noise: Noise | str = Noise.OFF
    ) -> Staquia:
        """A system whose digits are the ``zero`` and every character from ``first`` to ``last``.

        ``ln`` is the length of ``N``, ``lz`` the maximum length of ``Z`` and ``threshold`` a factor from 0 to 1: the
        threshold is reached at the length ``ceil((1 - threshold) * (ln + lz))``. Without noise unless you pass it.

        >>> Staquia.create("!", "a", "z", 5, 15, 0.15).threshold_length
        17
        """
        return cls(NumberSystem.from_range(zero, first, last, ln=ln, lz=lz, threshold=threshold, noise=noise))

    @classmethod
    def from_characters(
        cls, characters: str, ln: int, lz: int, threshold: float, *, noise: Noise | str = Noise.OFF
    ) -> Staquia:
        """A system whose digits are these characters: the zero followed by every digit, sorted by their code.

        Without noise unless you pass it.

        >>> system = Staquia.from_characters("0bcdfghjklmnpqrstvwxyz", 3, 8, 0.1)
        >>> system.base, system.middle
        (22, 'n')
        """
        return cls(NumberSystem.from_characters(characters, ln=ln, lz=lz, threshold=threshold, noise=noise))

    @classmethod
    def default(
        cls,
        *,
        ln: int = presets.LN,
        lz: int = presets.LZ,
        threshold: float = presets.THRESHOLD,
        noise: Noise | str = Noise.LOW,
    ) -> Staquia:
        """The zero ``!`` and the characters from ``°`` (U+00B0) to ``ұ`` (U+04B1): base 1027, the shortest positions.

        Like every preset: ``ln = 5``, ``lz = 20``, a threshold of ``0.15`` and low noise, each one can be changed.
        """
        return cls(presets.default(ln, lz, threshold, noise))

    @classmethod
    def alphabet(
        cls,
        *,
        ln: int = presets.LN,
        lz: int = presets.LZ,
        threshold: float = presets.THRESHOLD,
        noise: Noise | str = Noise.LOW,
    ) -> Staquia:
        """The zero ``!`` and the letters from ``a`` to ``z``: base 27, the system of the documentation."""
        return cls(presets.alphabet(ln, lz, threshold, noise))

    @classmethod
    def ascii(
        cls,
        *,
        ln: int = presets.LN,
        lz: int = presets.LZ,
        threshold: float = presets.THRESHOLD,
        noise: Noise | str = Noise.LOW,
    ) -> Staquia:
        """The zero ``!`` and the printable ASCII from ``#`` to ``~`` without ``"``, ``'``, ``\\`` and the backtick:
        base 90, no escaping in JSON, SQL, Python or JavaScript strings, or logs."""
        return cls(presets.ascii(ln, lz, threshold, noise))

    @classmethod
    def url_safe(
        cls,
        *,
        ln: int = presets.LN,
        lz: int = presets.LZ,
        threshold: float = presets.THRESHOLD,
        noise: Noise | str = Noise.LOW,
    ) -> Staquia:
        """The zero ``-`` and the other base64url characters, sorted by their code: base 64, safe in URLs."""
        return cls(presets.url_safe(ln, lz, threshold, noise))

    @classmethod
    def base36(
        cls,
        *,
        ln: int = presets.LN,
        lz: int = presets.LZ,
        threshold: float = presets.THRESHOLD,
        noise: Noise | str = Noise.LOW,
    ) -> Staquia:
        """The zero ``0`` and the digits ``1`` to ``9`` and ``a`` to ``z``: base 36, for case-insensitive collations."""
        return cls(presets.base36(ln, lz, threshold, noise))

    # Positions

    def start(self) -> PositionResult:
        """The first position of a list: the middle digit repeated in the whole ``N``."""
        return self._system.start()

    def next(self, reference: Position) -> PositionResult:
        """The position right after another: ``N + 1``, so stacking never makes positions longer."""
        return self._system.next(reference)

    def previous(self, reference: Position) -> PositionResult:
        """The position right before another: ``N - 1``."""
        return self._system.previous(reference)

    def core(self, before: Position, after: Position) -> PositionResult:
        """A position between two others, in either order."""
        return self._system.core(before, after)

    def forge(self, string: str) -> PositionResult:
        """The position of a string, checking that every character is a digit of the system.

        Check positions coming from outside (an API, a form, the database) with it.

        >>> Staquia.alphabet().forge("abC").error.index
        2
        """
        return self._system.forge(string)

    def from_digits(self, digits: list[int] | tuple[int, ...]) -> PositionResult:
        """The position of its digits (``position.digits``), ``N`` followed by ``Z``, the most significant first."""
        return self._system.from_digits(digits)

    def spread(self, left: Position, right: Position, count: int) -> list[Position] | None:
        """``count`` positions spread evenly between two others, at most 2 digits longer than ``N``; ``None`` if they
        don't fit."""
        return self._system.spread(left, right, count)

    def stack_room(self, count: int) -> SystemOverflowError | None:
        """Whether ``count`` positions fit stacked from ``start``: ``None`` when they do, else the edge error."""
        return self._system.stack_room(count)

    # Noise

    @property
    def noise(self) -> Noise:
        """How many random digits end every new position."""
        return self._system.noise

    def noisy(self) -> None:
        """Turns the noise back on, after ``deterministic`` (without noise it changes nothing)."""
        self._system.noisy()

    def deterministic(self) -> None:
        """Creates the positions without the random digits, without changing the noise level."""
        self._system.deterministic()

    def is_collision_risk(self, position: Position) -> bool:
        """Whether the random digits can't fit whole after this position."""
        return self._system.is_collision_risk(position)

    # Checks

    def has_overflow(self, position: Position) -> bool:
        """Whether the position is longer than the maximum length of the system."""
        return self._system.has_overflow(position)

    def is_threshold_reached(self, position: Position) -> bool:
        """Whether the position reached the threshold: valid, but the list should be spaced again soon."""
        return self._system.is_threshold_reached(position)

    def owns(self, position: Position) -> bool:
        """Whether the position was created by a system with the same digits and ``ln``."""
        return self._system.owns(position)

    # Properties

    @property
    def zero(self) -> str:
        """The character of the zero digit."""
        return self._system.signature.zero

    @property
    def first(self) -> str:
        """The character of the first digit."""
        return self._system.signature.first

    @property
    def last(self) -> str:
        """The character of the last digit."""
        return self._system.signature.last

    @property
    def characters(self) -> str | None:
        """The characters of a set, ``None`` for a range (also a set of consecutive characters)."""
        return self._system.signature.characters

    @property
    def middle(self) -> str:
        """The character of the middle digit, the one repeated by ``start``."""
        return self._system.signature.middle()

    @property
    def base(self) -> int:
        """The number of digits, the zero included."""
        return self._system.base

    @property
    def ln(self) -> int:
        """The length of ``N``."""
        return self._system.ln

    @property
    def lz(self) -> int:
        """The maximum length of ``Z``."""
        return self._system.lz

    @property
    def threshold(self) -> float:
        """The threshold factor, from 0 to 1."""
        return self._system.factor

    @property
    def max_length(self) -> int:
        """The maximum length of a position, ``ln + lz``: the size of the database column."""
        return self._system.lmax

    @property
    def threshold_length(self) -> int:
        """The length that reaches the threshold, ``ceil((1 - threshold) * max_length)``."""
        return self._system.lthreshold

    @property
    def system(self) -> NumberSystem:
        """The number system, with the internals of the library."""
        return self._system

    def __eq__(self, other: object) -> bool:
        return self._system == other._system if isinstance(other, Staquia) else NotImplemented

    def __hash__(self) -> int:
        return hash(self._system)

    def __repr__(self) -> str:
        digits = (
            f"characters={self.characters!r}"
            if self.characters is not None
            else f"zero={self.zero!r}, first={self.first!r}, last={self.last!r}"
        )
        return f"Staquia({digits}, ln={self.ln}, lz={self.lz}, threshold={self.threshold}, noise='{self.noise}')"
