"""Forging and comparing positions: the port of the JavaScript ``integration-tests/staquia`` forge specs."""

import itertools

import pytest

from tests.support.staquia import assert_before, assert_invalid, forge, system


@pytest.mark.parametrize(
    ("string", "expected"),
    [
        pytest.param("abc", "abc!!", id="pads_three_characters"),
        pytest.param("xy", "xy!!!", id="pads_two_characters"),
        pytest.param("b", "b!!!!", id="pads_one_character"),
    ],
)
def test_staquia_forge_pads(string: str, expected: str) -> None:
    """Should pad a short string to the right with zeroes."""
    assert str(forge(string)) == expected


def test_staquia_forge_keeps_order() -> None:
    """Should keep the string order of the forged strings."""
    positions = [forge(s) for s in ["abc", "abcs", "b", "bbbb", "mmmm!m", "mmmma", "xy", "zzzz"]]
    for left, right in itertools.pairwise(positions):
        assert_before(left, right)


def test_staquia_forge_round_trip() -> None:
    """Should forge back the same position from its string representation."""
    sut = system()
    start = sut.start().unwrap()
    following = sut.next(start).unwrap()
    for position in (start, following, sut.previous(start).unwrap(), sut.core(start, following).unwrap()):
        forged = sut.forge(str(position)).unwrap()
        assert str(forged) == str(position)
        assert forged == position


@pytest.mark.parametrize(
    ("string", "index"),
    [
        pytest.param("¼¼¼¼¿!", 0, id="rejects_foreign_characters: from another system"),
        pytest.param("abcD", 3, id="rejects_foreign_characters: uppercase is below 'a'"),
        pytest.param("ab{c", 2, id="rejects_foreign_characters: right after the last character"),
        pytest.param("mmmm!m😀", 6, id="rejects_foreign_characters: outside the Basic Multilingual Plane"),
        pytest.param('a"aa', 1, id="rejects_characters_between_zero_and_first"),
        pytest.param("aa`a", 2, id="rejects_characters_between_zero_and_first"),
        pytest.param("aaa0", 3, id="rejects_characters_between_zero_and_first"),
    ],
)
def test_staquia_forge_rejects(string: str, index: int) -> None:
    assert_invalid(string, index)


def test_staquia_forge_accepts_edge_characters() -> None:
    """Should accept the zero, the first and the last characters."""
    assert str(forge("!azz!a")) == "!azz!a"


def test_staquia_compare_different_z_lengths() -> None:
    """Should compare positions with different z lengths by their string order."""
    assert_before(forge("mmmm!m"), forge("mmmma"))
    assert_before(forge("mmmm!"), forge("mmmm!m"))
    assert_before(forge("mmmma"), forge("mmmmaa"))
    assert_before(forge("mmmm!z"), forge("mmmma!"))


def test_staquia_compare_trailing_zeroes() -> None:
    """Should consider trailing zeroes as equal positions."""
    assert forge("mmmma") == forge("mmmma!!")
