"""Python-only behavior of Position and Signature: value semantics, ordering, hashing and the lexicon."""

import dataclasses
import pickle
import random

import pytest

from staquia.entities.position import Position
from staquia.entities.signature import Signature
from tests.support.alphabet import SIGNATURE, position

SET = Signature("-", "0", "z", 3, "-0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz")


def test_sections_and_string() -> None:
    sut = position("abcd", "efg")
    assert sut.n == (1, 2, 3, 4)
    assert sut.z == (5, 6, 7)
    assert str(sut) == "abcdefg"
    assert len(sut) == 7
    assert repr(sut) == 'Position("abcdefg")'


def test_measured_defaults_to_the_number_of_digits() -> None:
    assert position("mmmm", "!").measured == 5
    assert Position(SIGNATURE, (1, 2, 3, 4, 0), measured=2).measured == 2


def test_trailing_zeroes_of_z_do_not_change_the_value() -> None:
    assert position("mmmm", "a") == position("mmmm", "a!!")
    assert hash(position("mmmm", "a")) == hash(position("mmmm", "a!!"))
    assert len({position("mmmm", "a"), position("mmmm", "a!"), position("mmmm", "b")}) == 2


@pytest.mark.parametrize("seed", range(10))
def test_positions_sort_like_their_strings(seed: int) -> None:
    generator = random.Random(seed)
    letters = "!abcdefghijklmnopqrstuvwxyz"
    positions = [
        position(
            "".join(generator.choice(letters) for _ in range(4)),
            "".join(generator.choice(letters) for _ in range(generator.randint(1, 6))).rstrip("!") or "!",
        )
        for _ in range(50)
    ]
    assert [str(p) for p in sorted(positions)] == sorted(str(p) for p in positions)


def test_positions_are_immutable_values() -> None:
    sut = position("mmmm", "!")
    with pytest.raises(dataclasses.FrozenInstanceError):
        sut.digits = ()  # type: ignore[misc]
    assert pickle.loads(pickle.dumps(sut)) == sut
    assert position("mmmm", "!") != "mmmm!"


def test_range_signature() -> None:
    assert SIGNATURE.base == 27
    assert SIGNATURE.middle() == "m"
    assert [SIGNATURE.code(c) for c in "!az?"] == [0, 1, 26, None]
    assert SIGNATURE.code("ab") is None
    assert SIGNATURE.character(26) == "z"


def test_set_signature() -> None:
    assert SET.base == 64
    # The middle digit of 1..63 is 32, the same the range formula gives
    assert SET.middle() == SET.characters[32]  # type: ignore[index]
    assert [SET.code(c) for c in "-0_z!"] == [0, 1, 37, 63, None]
    assert SET.character(37) == "_"
    assert SET.character(64) == "�"


def test_the_middle_of_a_range_matches_the_middle_of_the_same_set() -> None:
    letters = "!" + "".join(chr(c) for c in range(ord("a"), ord("z") + 1))
    assert Signature("!", "a", "z", 5, letters).middle() == SIGNATURE.middle()
