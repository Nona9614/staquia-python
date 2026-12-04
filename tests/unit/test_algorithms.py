"""The port of the JavaScript ``tests/specs/unit-tests/algorithms.test.ts`` (1 test) and
``tests/specs/integration-tests/algorithms/`` (27 tests), with the names of the Rust tests."""

import pytest

from staquia.aggregates.algorithms import after, before, between, clean, diverge, substract
from staquia.entities.digits import Digits
from tests.support.alphabet import SYSTEM, alpha, text


def assert_number(result: Digits, lower: int, upper: int, expected: str) -> None:
    """Asserts the bounds and the letters of a result."""
    assert (result.lower, result.upper, text(result)) == (lower, upper, expected)


def test_after() -> None:
    """Should go one value after: the last digit carries to a new one."""
    result = after(SYSTEM, alpha("z"), False)
    assert result.upper == 1
    assert text(result) == "a!"


@pytest.mark.parametrize(
    ("value", "upper", "expected"),
    [
        pytest.param("aaa", 2, "aab", id="number_aaa: Should go from 'aaa' to 'aab'"),
        pytest.param("az", 1, "b!", id="number_az: Should go (base * n + 1) place after"),
        pytest.param("azzz", 3, "b!!!", id="number_azzz: Should resolve multiple overflows"),
    ],
)
def test_after_number(value: str, upper: int, expected: str) -> None:
    assert_number(after(SYSTEM, alpha(value), False), 0, upper, expected)


@pytest.mark.parametrize(
    ("value", "upper", "expected"),
    [
        pytest.param("z", 0, "y", id="number_z: Should go one value before"),
        pytest.param("z!", 1, "yz", id="number_z0: Should go (base * n - 1) place before when starts with 'zero'"),
    ],
)
def test_before_number(value: str, upper: int, expected: str) -> None:
    assert_number(before(SYSTEM, alpha(value), False), 0, upper, expected)


@pytest.mark.parametrize(
    ("left", "right", "round_up", "bounds", "expected"),
    [
        pytest.param("yz", "za", False, (0, 1), "z!", id="yz_za: Should resolve overflow after substraction"),
        pytest.param("akz", "abyn", False, (0, 3), "!ort", id="akz_abyn: Should resolve hidden leading zero"),
        pytest.param("!!abz", "abzaa", False, (0, 4), "!o!b!", id="00abz_abzaa: Should consider leading zeroes"),
        pytest.param("abyzz", "abz", True, (0, 4), "!o!am", id="abyzz_abz_round: Should resolve a coersive no room"),
        pytest.param("r", "ri", False, (-1, 1), "imm", id="r_ri: Should resolve hidden leading zero"),
        pytest.param("a", "z", False, (-1, 0), "mm", id="a_z: Should get the exact middle point"),
        pytest.param("a", "z", True, (0, 0), "n", id="a_z_round: Should get the middle value rounded"),
        pytest.param("a", "c", True, (0, 0), "b", id="a_c_round: Should get the middle value rounded"),
    ],
)
def test_between(left: str, right: str, round_up: bool, bounds: tuple[int, int], expected: str) -> None:
    assert_number(between(SYSTEM, alpha(left), alpha(right), round_up), *bounds, expected)


@pytest.mark.parametrize(
    ("left", "right", "bounds", "expected"),
    [
        pytest.param("!xca", "!xaa", (0, 2), "!xb", id="0xca_0xaa: Should handle complex numbers"),
        pytest.param("yz", "zzzy", (0, 1), "zl", id="yz_zzzy: Should avoid overlap in the limit of the system"),
        pytest.param("a", "zz", (0, 0), "n", id="a_zz: Should get the middle character ignoring the offset"),
        pytest.param("!!a", "!!z", (0, 2), "!!n", id="00a_00z: Should ignore and concat again leading zeroes"),
        pytest.param("az", "b!", (-1, 1), "azm", id="az_b0: Should extend itself when there is no room"),
        pytest.param("ng", "n", (0, 1), "nd", id="ng_n: Should order the values before evaluation"),
        pytest.param("abba", "abccc", (0, 3), "abbo", id="abba_abccc: Should ignore repeated values"),
        pytest.param("nnnn", "nnno", (-1, 3), "nnnnm", id="nnnn_nnno: Should extend because zero space"),
        pytest.param("!", "z", (0, 0), "m", id="0_z: Should get the value before the middle value"),
        pytest.param("a", "z", (0, 0), "n", id="a_z: Should get the middle value from the system"),
    ],
)
def test_diverge(left: str, right: str, bounds: tuple[int, int], expected: str) -> None:
    assert_number(diverge(SYSTEM, alpha(left), alpha(right)), *bounds, expected)


@pytest.mark.parametrize(
    ("before_value", "value", "after_value", "upper", "expected"),
    [
        pytest.param("yz", "zlzz", "zzzy", 1, "zl", id="yz_zlzz_zzzy: Should clean the extra 'zz' values"),
        pytest.param("!xaa", "!xba", "!xca", 2, "!xb", id="0xaa_0xba_0xca: Should clean the extra 'A' values"),
        pytest.param("az", "azm", "b!", 2, "azm", id="az_azm_b0: Should not clean the value as there is no space"),
    ],
)
def test_clean(before_value: str, value: str, after_value: str, upper: int, expected: str) -> None:
    assert_number(clean(alpha(value), alpha(before_value), alpha(after_value)), 0, upper, expected)


def test_substract_mmmm_from_mmmn() -> None:
    """Should resolve when the left operand is smaller and result in 1."""
    result, negative = substract(SYSTEM, alpha("mmmm"), alpha("mmmn"))
    assert negative
    assert_number(result, 0, 0, "a")
