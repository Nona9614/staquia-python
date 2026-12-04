"""The data of a number system."""

from __future__ import annotations

from dataclasses import dataclass, field

from staquia.aggregates import definition, spacer, verifier
from staquia.aggregates.forger import PositionResult, compose, forge, from_digits
from staquia.aggregates.noise import is_collision_risk
from staquia.entities.deterministic_forger import DETERMINISTIC
from staquia.entities.noisy_forger import NOISY
from staquia.entities.position import Position
from staquia.entities.signature import Signature
from staquia.enums.noise import Noise
from staquia.protocols.forger import Forger


@dataclass(slots=True, eq=False)
class NumberSystem:
    """The characters, lengths and noise of a system, with the lengths derived from them.

    Create it with ``from_range`` or ``from_characters``: they check the configuration (raising ``CreateError``) and
    derive the lengths, so every system that exists is valid. It keeps the state only, the functions that use it are
    mounted from their aggregates.

    >>> system = NumberSystem.from_range("!", "a", "z", ln=5, lz=15, threshold=0.15)
    >>> system.base, system.lmax, system.lthreshold
    (27, 20, 17)
    >>> start = system.start()
    >>> if start.ok:
    ...     print(start.value)
    mmmmm!
    """

    signature: Signature
    lz: int
    factor: float
    """The threshold factor, from 0 to 1."""
    lthreshold: int
    """The length that reaches the threshold, ``ceil((1 - factor) * lmax)``."""
    noise: Noise = Noise.OFF
    forger: Forger = field(default=DETERMINISTIC, repr=False)
    """Which forger creates the new positions: changed by ``noisy`` and ``deterministic``."""

    @classmethod
    def from_range(
        cls, zero: str, first: str, last: str, *, ln: int, lz: int, threshold: float, noise: Noise | str = Noise.OFF
    ) -> NumberSystem:
        """A system whose digits are the ``zero`` and every character from ``first`` to ``last``."""
        return cls._create(definition.range_characters(zero, first, last), ln, lz, threshold, noise)

    @classmethod
    def from_characters(
        cls, characters: str, *, ln: int, lz: int, threshold: float, noise: Noise | str = Noise.OFF
    ) -> NumberSystem:
        """A system whose digits are these characters: the zero followed by every digit, sorted by their code."""
        return cls._create(definition.set_characters(characters), ln, lz, threshold, noise)

    @classmethod
    def _create(
        cls, characters: tuple[str, str, str, str | None], ln: int, lz: int, threshold: float, noise: Noise | str
    ) -> NumberSystem:
        lthreshold = definition.threshold_length(ln, lz, threshold)
        level = definition.noise_level(lz, noise)
        system = cls(Signature(*characters[:3], ln, characters[3]), lz, threshold, lthreshold, level)
        system.noisy()
        return system

    @property
    def base(self) -> int:
        """The number of digits, the zero included."""
        return self.signature.base

    @property
    def ln(self) -> int:
        """The length of ``N``."""
        return self.signature.ln

    @property
    def lmax(self) -> int:
        """The maximum length of a position, ``ln + lz``."""
        return self.signature.ln + self.lz

    @property
    def lr(self) -> int:
        """The random digits at the end of every new position."""
        return self.noise.digits

    @property
    def lu(self) -> int:
        """The digits of ``Z`` left for the order, ``lz - lr``."""
        return self.lz - self.lr

    def noisy(self) -> None:
        """Uses the noisy forger when the system has noise (without noise it changes nothing)."""
        self.forger = DETERMINISTIC if self.noise is Noise.OFF else NOISY

    def deterministic(self) -> None:
        """Uses the deterministic forger, even when the system has noise."""
        self.forger = DETERMINISTIC

    def start(self) -> PositionResult:
        """The first position of a list."""
        return self.forger.start(self)

    def next(self, reference: Position) -> PositionResult:
        """The position right after another."""
        return self.forger.next(self, reference)

    def previous(self, reference: Position) -> PositionResult:
        """The position right before another."""
        return self.forger.previous(self, reference)

    def core(self, before: Position, after: Position) -> PositionResult:
        """A position between two others, in either order."""
        return self.forger.core(self, before, after)

    forge = forge
    from_digits = from_digits
    compose = compose
    has_overflow = verifier.has_overflow
    is_threshold_reached = verifier.is_threshold_reached
    owns = verifier.owns
    is_collision_risk = is_collision_risk
    spread = spacer.spread
    stack_room = spacer.stack_room

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, NumberSystem):
            return NotImplemented
        return (self.signature, self.lz, self.factor, self.noise) == (
            other.signature,
            other.lz,
            other.factor,
            other.noise,
        )

    def __hash__(self) -> int:
        return hash((self.signature, self.lz, self.factor, self.noise))
