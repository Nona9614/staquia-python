"""Python-only behavior of Noise and Direction: they are strings too."""

import pytest

from staquia import Direction, Noise


@pytest.mark.parametrize(("noise", "digits"), [(Noise.OFF, 0), (Noise.LOW, 1), (Noise.HIGH, 2)])
def test_noise_has_its_random_digits(noise: Noise, digits: int) -> None:
    assert noise.digits == digits


def test_noise_is_created_from_its_string() -> None:
    noise = Noise("high")
    assert noise == "high"
    assert noise is Noise.HIGH
    assert str(Noise.LOW) == "low"
    assert f"{Noise.OFF}" == "off"


def test_an_unknown_noise_is_a_value_error() -> None:
    with pytest.raises(ValueError, match="'loud' is not a valid Noise"):
        Noise("loud")


def test_direction_is_a_string_too() -> None:
    assert Direction("next") is Direction.NEXT
    assert str(Direction.PREVIOUS) == "previous"
