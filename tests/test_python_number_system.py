"""Python-only behavior of NumberSystem: the configuration checks and the system operations."""

import pytest

from staquia.entities.number_system import NumberSystem
from staquia.errors import CreateError, InvalidCharacterError, SystemMismatchError, SystemOverflowError

ALPHABET = NumberSystem.from_range("!", "a", "z", ln=5, lz=15, threshold=0.15)


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        pytest.param(("a", "!", "z"), "zero < first <= last", id="order"),
        pytest.param(("!", "a", "😀"), r"U\+1F600", id="above U+FFFF"),
        pytest.param(("!", "a", "\ud800"), r"U\+D800", id="a surrogate"),
        pytest.param(("!", "퟿", ""), r"U\+E000", id="a range over the surrogates"),
        pytest.param(("!", "ab", "z"), "single characters", id="not a character"),
    ],
)
def test_invalid_characters(arguments: tuple[str, str, str], message: str) -> None:
    with pytest.raises(CreateError, match=message):
        NumberSystem.from_range(*arguments, ln=5, lz=15, threshold=0.15)


@pytest.mark.parametrize(
    ("ln", "lz", "threshold", "message"),
    [
        (0, 15, 0.15, r"got ln = 0, lz = 15"),
        (20, 13, 0.15, r"ln \+ lz <= 32"),
        (5, 15, 1.5, r"got 1\.5"),
    ],
)
def test_invalid_lengths(ln: int, lz: int, threshold: float, message: str) -> None:
    with pytest.raises(CreateError, match=message):
        NumberSystem.from_range("!", "a", "z", ln=ln, lz=lz, threshold=threshold)


@pytest.mark.parametrize(
    ("characters", "message"),
    [
        ("!", "got 1 characters"),
        ("!ba", "index 2"),
        ("a!", "index 1"),
    ],
)
def test_invalid_sets(characters: str, message: str) -> None:
    with pytest.raises(CreateError, match=message):
        NumberSystem.from_characters(characters, ln=5, lz=15, threshold=0.15)


def test_a_noise_needs_room_in_z() -> None:
    with pytest.raises(CreateError, match="lz >= 4"):
        NumberSystem.from_range("!", "a", "z", ln=5, lz=3, threshold=0.15, noise="high")


def test_an_unknown_noise_is_a_create_error() -> None:
    with pytest.raises(CreateError, match=r"The noise must be 'off', 'low' or 'high' \(got 'loud'\)\."):
        NumberSystem.from_range("!", "a", "z", ln=5, lz=15, threshold=0.15, noise="loud")


def test_a_consecutive_set_is_the_same_system_as_its_range() -> None:
    letters = "!" + "".join(chr(c) for c in range(ord("a"), ord("z") + 1))
    sut = NumberSystem.from_characters(letters, ln=5, lz=15, threshold=0.15)
    assert sut.signature.characters is None
    assert sut == ALPHABET
    assert hash(sut) == hash(ALPHABET)


def test_derived_lengths() -> None:
    assert (ALPHABET.ln, ALPHABET.lz, ALPHABET.lmax, ALPHABET.lthreshold) == (5, 15, 20, 17)
    assert (ALPHABET.lr, ALPHABET.lu) == (0, 15)


def test_positions_from_another_system_are_a_mismatch() -> None:
    digits = NumberSystem.from_range("#", "0", "9", ln=5, lz=15, threshold=0.15)
    error = ALPHABET.next(digits.start().unwrap()).error  # type: ignore[union-attr]
    assert isinstance(error, SystemMismatchError)


def test_the_edges_of_n() -> None:
    last = ALPHABET.forge("zzzzz").unwrap()
    first = ALPHABET.forge("!!!!!").unwrap()
    edge = ALPHABET.next(last).error  # type: ignore[union-attr]
    assert isinstance(edge, SystemOverflowError)
    assert edge.direction == "next"
    assert ALPHABET.previous(first).error.direction == "previous"  # type: ignore[union-attr]


def test_forge_reports_the_digits_of_the_system() -> None:
    error = ALPHABET.forge("abC").error  # type: ignore[union-attr]
    assert isinstance(error, InvalidCharacterError)
    assert (error.index, error.character) == (2, "C")
    assert "the zero '!' or a character from 'a' to 'z'" in str(error)


def test_core_between_neighbors() -> None:
    start = ALPHABET.start().unwrap()
    after = ALPHABET.next(start).unwrap()
    middle = ALPHABET.core(after, start).unwrap()
    assert (str(start), str(middle), str(after)) == ("mmmmm!", "mmmmmn", "mmmmn!")
    assert start < middle < after
    assert ALPHABET.owns(middle)
    assert not ALPHABET.is_threshold_reached(middle)
