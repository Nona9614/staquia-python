"""The noisy positions of a system: levels, seeds and switching the noise. The port of the Rust
``tests/noise/positions.rs`` (the JavaScript ``noise.spec.ts`` names) that only needs a system; the preset defaults
come with the ``Staquia`` class."""

import threading

import pytest

from staquia import CreateError, Noise
from staquia.aggregates.noise import noise_seed
from staquia.entities.number_system import NumberSystem


def alphabet(noise: Noise) -> NumberSystem:
    """The alphabet preset with this noise: ln = 5, lz = 20, a threshold of 0.15."""
    return NumberSystem.from_range("!", "a", "z", ln=5, lz=20, threshold=0.15, noise=noise)


def test_noise_off() -> None:
    """Should create the same positions as before without noise."""
    system = alphabet(Noise.OFF)
    assert system.noise is Noise.OFF
    start = system.start().unwrap()
    assert str(start) == "mmmmm!"
    following = system.next(start).unwrap()
    assert str(following) == "mmmmn!"
    assert str(system.core(start, following).unwrap()) == "mmmmmn"


def test_noise_stack() -> None:
    """Should end the stacked positions with the random digits."""
    # SplitMix64 from the seed 0 draws 0.8833..., 0.4315... and 0.0264...: the last random digit is 1 + floor(x * 26)
    noise_seed(0)
    low = alphabet(Noise.LOW)
    start = low.start().unwrap()
    assert str(start) == "mmmmmw"
    assert str(low.next(start).unwrap()) == "mmmmnl"
    assert str(low.previous(start).unwrap()) == "mmmmla"
    # The first random digit is floor(x * 27) and can be the zero, only the last one can't
    noise_seed(0)
    assert str(alphabet(Noise.HIGH).start().unwrap()) == "mmmmmwl"


def test_noise_seed_repeats() -> None:
    """Should repeat the same positions with the same seed."""

    def positions() -> list[str]:
        system = alphabet(Noise.HIGH)
        start = system.start().unwrap()
        following = system.next(start).unwrap()
        return [str(p) for p in (start, following, system.core(start, following).unwrap())]

    noise_seed(42)
    first = positions()
    noise_seed(42)
    assert positions() == first
    noise_seed(43)
    assert positions() != first


def test_noise_threads_differ() -> None:
    """Should give every thread its own seed."""
    draws: list[list[str]] = []

    def draw() -> None:
        system = alphabet(Noise.HIGH)
        draws.append([str(system.start().unwrap()) for _ in range(8)])

    for _ in range(2):
        thread = threading.Thread(target=draw)
        thread.start()
        thread.join()
    assert draws[0] != draws[1]


def test_noise_keeps_n() -> None:
    """Should only add the random digits to Z: N is the exact one."""
    exact = alphabet(Noise.OFF)
    noise_seed(12)
    noisy = alphabet(Noise.HIGH)
    reference = exact.start().unwrap()
    for _ in range(20):
        position = str(noisy.next(reference).unwrap())
        expected = exact.next(reference).unwrap()
        assert position[:5] == str(expected)[:5]
        assert len(position) == 7
        reference = expected


def test_noise_switch() -> None:
    """Should switch the noise off and on again."""
    noise_seed(0)
    system = alphabet(Noise.HIGH)
    system.deterministic()
    assert str(system.start().unwrap()) == "mmmmm!"
    system.noisy()
    assert str(system.start().unwrap()) == "mmmmmwl"
    # Without noise, noisy changes nothing
    exact = alphabet(Noise.OFF)
    exact.noisy()
    assert str(exact.start().unwrap()) == "mmmmm!"


def test_noise_last_digit() -> None:
    """Should never end a position with the zero."""
    noise_seed(5)
    system = alphabet(Noise.HIGH)
    zero_first = 0
    for _ in range(3000):
        start = str(system.start().unwrap())
        assert not start.endswith("!")
        zero_first += start[5] == "!"
    # The first random digit can be the zero (about 1 in 27)
    assert zero_first > 0


@pytest.mark.parametrize(
    ("lz", "noise", "valid"),
    [(3, Noise.HIGH, False), (4, Noise.HIGH, True), (3, Noise.LOW, True), (1, Noise.OFF, True)],
)
def test_noise_needs_room_in_lz(lz: int, noise: Noise, valid: bool) -> None:
    """Should reject a noise that doesn't leave 2 digits of lz for the order."""
    if valid:
        NumberSystem.from_range("!", "a", "z", ln=5, lz=lz, threshold=0.15, noise=noise)
    else:
        with pytest.raises(CreateError, match=f"got lz = {lz}"):
            NumberSystem.from_range("!", "a", "z", ln=5, lz=lz, threshold=0.15, noise=noise)


def test_noise_systems_compare_without_the_forger() -> None:
    """Should compare systems by their configuration, not by the forger in use."""
    system = alphabet(Noise.HIGH)
    system.deterministic()
    assert system == alphabet(Noise.HIGH)
    assert alphabet(Noise.HIGH) != alphabet(Noise.LOW)
