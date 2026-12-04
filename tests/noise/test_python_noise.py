"""Python-only behavior of the noise: forked processes, seeds of any size and the collision risk."""

import os

import pytest

from staquia import CollisionRiskError, Err, Noise, Ok, ThresholdReachedError
from staquia.aggregates.noise import noise_seed, random
from staquia.entities.number_system import NumberSystem
from staquia.entities.position import Position


@pytest.mark.skipif(not hasattr(os, "fork"), reason="fork is POSIX only")
def test_a_forked_process_draws_other_digits() -> None:
    """gunicorn and Celery workers are forks: each one must take a new seed instead of the parent's copy."""
    noise_seed(7)
    read, write = os.pipe()
    pid = os.fork()
    if pid == 0:  # pragma: no cover - the child process
        os.write(write, repr([random() for _ in range(4)]).encode())
        os._exit(0)
    os.close(write)
    with os.fdopen(read) as pipe:
        child = pipe.read()
    os.waitpid(pid, 0)
    assert child != repr([random() for _ in range(4)])


def test_seeds_of_any_size_wrap_to_64_bits() -> None:
    noise_seed(-1)
    negative = random()
    noise_seed((1 << 64) - 1)
    assert random() == negative


def test_without_a_seed_every_run_differs() -> None:
    noise_seed()
    first = [random() for _ in range(4)]
    noise_seed()
    assert [random() for _ in range(4)] != first


def test_the_numbers_are_from_zero_to_one() -> None:
    noise_seed(3)
    assert all(0 <= random() < 1 for _ in range(10_000))


def test_a_crowded_gap_is_a_collision_risk() -> None:
    """When the random digits don't fit whole the position is still valid, inside a CollisionRiskError."""
    noise_seed(1)
    # The "tiny" system of the fixtures: lmax = 6, the threshold at 6
    system = NumberSystem.from_range("!", "a", "z", ln=2, lz=4, threshold=0, noise=Noise.HIGH)
    before = system.forge("mm").unwrap()
    after = system.forge("mmab").unwrap()
    for _ in range(10):
        match system.core(before, after):
            case Err(CollisionRiskError() as risk):
                assert risk.random < 2
                assert isinstance(risk.position, Position)
                assert str(before) < str(risk.position) < str(after)
                assert system.is_collision_risk(risk.position)
                return
            case Ok(position) | Err(ThresholdReachedError(position)):
                assert isinstance(position, Position)
                after = position
    pytest.fail("The gap was never crowded enough for a collision risk.")
