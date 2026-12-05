"""The presets, the noise defaults and the room check (the Rust ``rust_presets.rs``, ``noise_defaults`` and the
spacer's ``stack_room_agrees_with_next``)."""

import pytest

from staquia import Err, Noise, Staquia, SystemOverflowError


def deterministic(sut: Staquia) -> Staquia:
    sut.deterministic()
    return sut


PRESETS = {
    "default": Staquia.default,
    "alphabet": Staquia.alphabet,
    "ascii": Staquia.ascii,
    "url_safe": Staquia.url_safe,
    "base36": Staquia.base36,
}


def test_staquia_presets_start() -> None:
    summary = [(sut.base, str(deterministic(sut).start().unwrap())) for sut in (p() for p in PRESETS.values())]
    assert summary == [(1027, "ʰʰʰʰʰ!"), (27, "mmmmm!"), (90, "PPPPP!"), (64, "VVVVV-"), (36, "iiiii0")]


@pytest.mark.parametrize("name", list(PRESETS))
def test_staquia_presets_lengths(name: str) -> None:
    sut = PRESETS[name]()
    assert (sut.ln, sut.lz, sut.max_length, sut.threshold, sut.threshold_length) == (5, 20, 25, 0.15, 22)


def test_noise_defaults() -> None:
    """Should use low noise in the presets and the default system, and none in create."""
    assert all(preset().noise is Noise.LOW for preset in PRESETS.values())
    assert Staquia.create("!", "a", "z", 5, 15, 0.15).noise is Noise.OFF
    assert Staquia.from_characters("0bcdfghjklmnpqrstvwxyz", 3, 8, 0.1).noise is Noise.OFF


def test_presets_take_overrides() -> None:
    sut = Staquia.url_safe(ln=6, noise="off")
    assert (sut.ln, sut.noise) == (6, Noise.OFF)
    assert str(sut.start().unwrap()) == "VVVVVV-"
    assert not sut.owns(Staquia.url_safe(noise="off").start().unwrap())


def test_staquia_presets_consecutive_set() -> None:
    letters = "!" + "".join(chr(c) for c in range(ord("a"), ord("z") + 1))
    sut = Staquia.from_characters(letters, 5, 20, 0.15)
    assert sut.characters is None
    assert sut == Staquia.alphabet(noise="off")
    position = Staquia.alphabet(noise="off").start().unwrap()
    assert sut.owns(position)
    assert str(sut.next(position).unwrap()) == "mmmmn!"


def test_systems_print_their_configuration() -> None:
    assert (
        repr(Staquia.alphabet()) == "Staquia(zero='!', first='a', last='z', ln=5, lz=20, threshold=0.15, noise='low')"
    )
    assert repr(Staquia.base36(noise="off")).startswith("Staquia(characters='0123456789abcdefghijklmnopqrstuvwxyz'")
    assert Staquia.default().middle == "ʰ"
    assert len({Staquia.ascii(), Staquia.ascii(), Staquia.ascii(noise="high")}) == 2


@pytest.mark.parametrize(
    ("first", "last", "ln"), [("a", "a", 1), ("a", "c", 1), ("a", "c", 2), ("a", "d", 2), ("a", "z", 2), ("a", "b", 3)]
)
def test_stack_room_agrees_with_next(first: str, last: str, ln: int) -> None:
    """stack_room(count) fails exactly when the count - 1 calls to next from start fail, with the same error."""
    sut = Staquia.create("!", first, last, ln, 3, 0.0)
    room = 0
    position = sut.start().unwrap()
    while True:
        room += 1
        result = sut.next(position)
        if isinstance(result, Err):
            edge = result.error
            break
        position = result.value
    assert isinstance(edge, SystemOverflowError)
    for count in (0, 1, max(room - 1, 0), room, room + 1, room + 10, 2**64):
        error = sut.stack_room(count)
        if count <= room:
            assert error is None
        else:
            assert error is not None
            assert (str(error.position), error.direction) == (str(edge.position), edge.direction)


def test_spread_between_two_positions() -> None:
    sut = Staquia.alphabet(noise="off")
    left = sut.forge("mmmmm").unwrap()
    right = sut.forge("mmmmn").unwrap()
    spread = sut.spread(left, right, 3)
    assert spread is not None
    assert [str(p) for p in spread] == sorted(str(p) for p in spread)
    assert str(left) < str(spread[0]) and str(spread[-1]) < str(right)
    assert sut.spread(left, right, 10_000) is None
