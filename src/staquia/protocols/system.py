"""What the algorithms need from a number system."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from staquia.entities.signature import Signature


class HasBase(Protocol):
    """A number system: the algorithms only need its ``base``, the count of digits including the zero."""

    @property
    def base(self) -> int: ...


class SystemLike(HasBase, Protocol):
    """A number system as the forger reads it: its digits and the lengths derived from its configuration."""

    @property
    def signature(self) -> Signature:
        """The characters and the length of ``N``."""
        ...

    @property
    def lmax(self) -> int:
        """The maximum length of a position, ``ln + lz``."""
        ...

    @property
    def lthreshold(self) -> int:
        """The length that reaches the threshold, ``ceil((1 - threshold) * lmax)``."""
        ...


class NoisySystemLike(SystemLike, Protocol):
    """A number system as the noise reads it: the forger's view plus the lengths of ``Z``."""

    @property
    def lz(self) -> int:
        """The maximum length of ``Z``."""
        ...

    @property
    def lr(self) -> int:
        """The random digits at the end of every new position."""
        ...

    @property
    def lu(self) -> int:
        """The digits of ``Z`` left for the order, ``lz - lr``."""
        ...
