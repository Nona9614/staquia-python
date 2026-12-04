"""The port of the JavaScript ``tests/specs/unit-tests/number/shape.test.ts``."""

from tests.support.alphabet import alpha, from_map, text, to_map


def test_clone() -> None:
    """Should clone all the digits."""
    sut = from_map({0: 1, 1: 1, 2: 1})
    copy = sut.copy()
    assert (sut.lower, sut.upper) == (0, 2)
    assert (copy.lower, copy.upper) == (0, 2)
    assert to_map(copy) == {0: 1, 1: 1, 2: 1}
    copy[0] = 5
    assert sut[0] == 1


def test_pop() -> None:
    """Should go pop the last digit."""
    sut = from_map({0: 1, 1: 1, 2: 1})
    sut.pop()
    assert (sut.lower, sut.upper) == (0, 1)
    assert [sut[0], sut[1], sut[2]] == [1, 1, 0]


def test_expand() -> None:
    """Should extend the number with 2 zeroes to the left."""
    abz = alpha("abz")
    abz.expand(2)
    assert text(abz) == "!!abz"


def test_extend() -> None:
    """Should extend the number with 2 zeroes to the right."""
    abz = alpha("abz")
    abz.extend(2)
    assert text(abz) == "abz!!"


def test_stack() -> None:
    """Should stack the passed number to the top of the caller."""
    number = alpha("zzzz")
    number.stack(alpha("nnnn"))
    assert text(number) == "nnnnzzzz"


def test_compact_number_000z000() -> None:
    """Should remove all leading zeroes."""
    number = alpha("!!!z!!!")
    number.compact()
    assert text(number) == "z!!!"


def test_compact_number_000000() -> None:
    """Should remove all leading zeroes."""
    number = alpha("!!!!!!")
    number.compact()
    assert text(number) == "!"


def test_shrink() -> None:
    """Should remove the least significant digits."""
    sut = from_map({0: 1, 1: 2, 2: 3, 3: 4})
    sut.shrink(2)
    assert (sut.lower, sut.upper) == (0, 1)
    assert to_map(sut) == {0: 3, 1: 4}


def test_shrink_all() -> None:
    """Should keep one digit when shrinking every digit."""
    sut = from_map({0: 1, 1: 2})
    sut.shrink(5)
    assert sut.upper == 0
    assert sut[0] == 0
