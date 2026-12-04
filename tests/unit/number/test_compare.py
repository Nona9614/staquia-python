"""The port of the JavaScript ``tests/specs/unit-tests/number/compare.test.ts``.

The JavaScript ``greater``, ``less``... methods are the comparison operators of ``Digits`` in Python.
"""

import pytest

from staquia.aggregates.number import compare
from tests.support.alphabet import alpha


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        pytest.param("a", "b", False, id="left_a_right_b: Should return false when the left number is not greater"),
        pytest.param("b", "a", True, id="left_b_right_a: Should return true when the number is greater"),
        pytest.param("cba", "abc", True, id="left_cba_right_abc: Should return true when the long number is greater"),
        pytest.param("xyz", "xyy", True, id="left_xyz_right_xyy: Should return true with repeated digits"),
    ],
)
def test_greater_than(left: str, right: str, expected: bool) -> None:
    assert (alpha(left) > alpha(right)) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        pytest.param("a", "b", False, id="left_a_right_b: Should return false when not greater or equal"),
        pytest.param("b", "a", True, id="left_b_right_a: Should return true when greater or equal"),
        pytest.param("!!n", "!n", True, id="left_00n_right_0n: Should return true when equal with leading zeroes"),
        pytest.param("cba", "abc", True, id="left_cba_right_abc: Should return true when the long number is greater"),
    ],
)
def test_greater_or_equal_than(left: str, right: str, expected: bool) -> None:
    assert (alpha(left) >= alpha(right)) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        pytest.param("b", "a", False, id="left_b_right_a: Should return false when the left number is not less"),
        pytest.param("a", "b", True, id="left_a_right_b: Should return true when the number is less"),
        pytest.param("abc", "cba", True, id="left_abc_right_cba: Should return true when the long number is less"),
        pytest.param("xyy", "xyzr", True, id="left_xyy_right_xyzr: Should return true with repeated digits"),
    ],
)
def test_less_than(left: str, right: str, expected: bool) -> None:
    assert (alpha(left) < alpha(right)) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        pytest.param("b", "a", False, id="left_b_right_a: Should return false when not less or equal"),
        pytest.param("a", "b", True, id="left_a_right_b: Should return true when less or equal"),
        pytest.param("n", "!!!n", True, id="left_n_right_00n: Should return true when equal with leading zeroes"),
        pytest.param("abc", "cba", True, id="left_abc_right_cba: Should return true when the long number is less"),
        pytest.param("xyy", "xyzr", True, id="left_xyy_right_xyzr: Should return true with repeated digits"),
    ],
)
def test_less_or_equal_than(left: str, right: str, expected: bool) -> None:
    assert (alpha(left) <= alpha(right)) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        pytest.param("a", "b", False, id="left_a_right_b: Should return false when not equal"),
        pytest.param("n", "n", True, id="left_n_right_n: Should return true when the number is equal"),
        pytest.param("xyz", "xyz", True, id="left_xyz_right_xyz: Should return true when the long number is equal"),
    ],
)
def test_equal_to(left: str, right: str, expected: bool) -> None:
    assert (alpha(left) == alpha(right)) is expected


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        pytest.param("tr!xu!", "tr!kzn", 1, id="left_tr0xu0_right_tr0kzn: Should return 'greater'"),
        pytest.param("!ufad", "ufad", 0, id="left_0ufad_right_ufad: Should return 'equal'"),
        pytest.param("plkg", "plkga", -1, id="left_plkg_right_plkga: Should return 'less'"),
    ],
)
def test_compare(left: str, right: str, expected: int) -> None:
    assert compare(alpha(left), alpha(right)) == expected
