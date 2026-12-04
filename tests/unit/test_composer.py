"""The port of the ``raw`` tests of the JavaScript ``tests/specs/integration-tests/composer.test.ts`` (the Rust
``aggregates/forger/tests.rs``), plus ``floor`` and ``ceil``. The ``reduce`` tests come with the forger."""

import pytest

from staquia.aggregates.composer import ceil, floor, raw
from tests.support.alphabet import SYSTEM, position, text


def test_raw_position_to_number() -> None:
    """Should transorm a position to a number."""
    number = raw(position("ozvx", "!klwqrbvdjeyh"))
    assert (number.lower, number.upper) == (0, 16)
    assert text(number) == "ozvx!klwqrbvdjeyh"


def test_raw_position_to_number_extended() -> None:
    """Should transorm a position to a number and extend it with zeroes."""
    number = raw(position("ozvx", "!klwqrbvdjeyh"))
    number.extend(4)
    assert (number.lower, number.upper) == (0, 20)
    assert text(number) == "ozvx!klwqrbvdjeyh!!!!"


@pytest.mark.parametrize(
    ("z", "width", "expected"),
    [
        pytest.param("ab", 8, "mmmmab!!", id="shorter: completed with zeroes"),
        pytest.param("abc", 6, "mmmmab", id="longer: the extra digits are dropped"),
    ],
)
def test_floor(z: str, width: int, expected: str) -> None:
    assert text(floor(position("mmmm", z), width)) == expected


@pytest.mark.parametrize(
    ("z", "width", "expected"),
    [
        pytest.param("ab", 8, "mmmmab!!", id="shorter: same as floor"),
        pytest.param("ab!!", 6, "mmmmab", id="only zeroes dropped: same as floor"),
        pytest.param("abc", 6, "mmmmac", id="a digit dropped: one more"),
        pytest.param("azc", 6, "mmmmb!", id="a digit dropped: the one more carries"),
    ],
)
def test_ceil(z: str, width: int, expected: str) -> None:
    assert text(ceil(SYSTEM, position("mmmm", z), width)) == expected
