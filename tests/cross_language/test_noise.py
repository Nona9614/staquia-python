"""Replays ``tests/fixtures/noise.tsv``: lists of noisy systems, the noise seeded with ``noise_seed`` at the start of
each scenario, so Python must draw the same random digits as JavaScript."""

from staquia import (
    CollisionRiskError,
    Err,
    LexicalList,
    Noise,
    Ok,
    Position,
    PositionError,
    Result,
    Staquia,
    ThresholdReachedError,
    noise_seed,
)
from tests.conftest import fixture_rows
from tests.cross_language.support import Task, affected, outcome, state
from tests.cross_language.test_positions import encode


def noisy(name: str, noise: str) -> Staquia:
    """The noisy systems of ``tests/fixtures/noise.ts``, by name."""
    match name:
        case "alphabet":
            return Staquia.alphabet(noise=noise)
        case "default":
            return Staquia.default(noise=noise)
        case "ascii":
            return Staquia.ascii(noise=noise)
        case "base36":
            return Staquia.base36(noise=noise)
        case "tiny":
            return Staquia.create("!", "a", "z", 2, 4, 0, noise=noise)
    raise AssertionError(name)


def encode_noisy(result: Result[Position, PositionError]) -> str:
    if isinstance(result, Err) and isinstance(result.error, CollisionRiskError):
        return f"!collision:{result.error.position}:{result.error.random}"
    return encode(result)


def usable(result: Result[Position, PositionError]) -> Position | None:
    """The position of a result, also inside a warning (it is still valid)."""
    match result:
        case Ok(position):
            return position
    error = result.error
    if isinstance(error, CollisionRiskError | ThresholdReachedError):
        assert isinstance(error.position, Position)
        return error.position
    return None


def test_noise_matches_javascript() -> None:
    failures = []
    total = 0
    current = ("", "", "")
    system = Staquia.default()
    items: LexicalList[Task] = LexicalList(system)
    high: Position | None = None
    for number, (name, noise, scenario, seed, operation, arguments, expected, expected_state) in enumerate(
        fixture_rows("noise.tsv"), 1
    ):
        if current != (name, noise, scenario):
            current = (name, noise, scenario)
            noise_seed(int(seed))
            system = noisy(name, noise)
            assert system.noise is Noise(noise)
            items = LexicalList(system)
            high = None
        match operation:
            case "push":
                result = outcome(items.append(Task(int(arguments))))
            case "unshift":
                result = outcome(items.appendleft(Task(int(arguments))))
            case "delete":
                result = outcome(items.remove(int(arguments)))
            case "move":
                item, after, before = arguments.split(",")
                moved = items.move(
                    int(item), after=int(after) if after else None, before=int(before) if before else None
                )
                result = outcome(moved)
            case "repair":
                result = affected(items.repair(int(arguments.rstrip(","))))
            case "core":
                a, b = (items.get(int(i)) for i in arguments.split(","))
                assert a is not None and b is not None
                result = encode_noisy(system.core(a.position, b.position))
            case "chain":
                first = items.first
                assert first is not None and first.next is not None
                second = items.get(first.next)
                assert second is not None
                core = system.core(first.position, high or second.position)
                high = usable(core)
                result = encode_noisy(core)
            case _:
                raise AssertionError(operation)
        if operation != "chain":
            high = None
        total += 1
        actual_state = state(items)
        if (result, actual_state) != (expected, expected_state):
            failures.append(
                f"line {number}: {name} {noise} {scenario} {operation}({arguments})\n"
                f"  python: {result} [{actual_state}]\n  js:     {expected} [{expected_state}]"
            )
    assert not failures, f"{len(failures)} of {total} differ:\n" + "\n".join(failures[:10])
    assert total == 7_334
