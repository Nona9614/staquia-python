"""Noisy lists: the port of the Rust ``tests/noise/lists.rs`` (the JavaScript ``noise.spec.ts`` names)."""

from staquia import (
    CollisionRiskError,
    LexicalList,
    Noise,
    Ok,
    Position,
    Staquia,
    SystemOverflowError,
    ThresholdReachedError,
    noise_seed,
)
from tests.support.lists import Random, Value


def alphabet(noise: Noise) -> Staquia:
    return Staquia.alphabet(noise=noise)


def strings(items: LexicalList[Value]) -> list[str]:
    return [str(item.position) for item in items]


def assert_string_order(items: LexicalList[Value]) -> None:
    """The positions are strictly increasing as plain strings, like a database with a binary collation."""
    values = [s.encode() for s in strings(items)]
    assert values == sorted(values)
    assert len(set(values)) == len(values)


def test_noise_after_rebalance() -> None:
    """Should keep the noise on after spacing the positions again."""
    items: LexicalList[Value] = LexicalList(alphabet(Noise.HIGH))
    for item_id in (1, 2, 3):
        items.append(Value(item_id)).unwrap()
    items.rebalance().unwrap()
    # N after "mmmmo!" and two random digits
    pushed = str(items.append(Value(4)).unwrap().position)
    assert (pushed[:5], len(pushed)) == ("mmmmp", 7)


def test_noise_core_between() -> None:
    """Should create the cores strictly between both positions as strings."""
    noise_seed(7)
    system = alphabet(Noise.HIGH)
    for a, b in [("mmmmm", "mmmmn"), ("mmmmm", "mmmmmab"), ("mmmmmzz", "mmmmn"), ("a", "b"), ("mmmmmb", "mmmmmc")]:
        low, high = system.forge(a).unwrap(), system.forge(b).unwrap()
        for _ in range(200):
            core = str(system.core(low, high).unwrap())
            assert str(low) < core < str(high)
            assert not core.endswith("!")


def test_noise_concurrent_moves() -> None:
    """Should give two clients moving into the same gap different positions."""

    def rows() -> list[Value]:
        return [Value(1, "mmmmm!"), Value(2, "mmmmn!"), Value(3, "mmmmo!"), Value(4, "mmmmp!")]

    noise_seed(1)
    client_a: LexicalList[Value] = LexicalList(alphabet(Noise.HIGH))
    client_b: LexicalList[Value] = LexicalList(alphabet(Noise.HIGH))
    client_a.set(rows()).unwrap()
    client_b.set(rows()).unwrap()
    # Both move an item between 1 and 2 at the same time
    third = client_a.move(3, after=1, before=2).unwrap().value.position
    fourth = client_b.move(4, after=1, before=2).unwrap().value.position
    assert third != fourth
    # The database merges both writes: the rows sorted as strings are a valid list
    merged = sorted(
        [Value(1, "mmmmm!"), Value(2, "mmmmn!"), Value(3, third), Value(4, fourth)],
        key=lambda row: row.position.encode(),
    )
    items: LexicalList[Value] = LexicalList(Staquia.alphabet())
    items.set(merged).unwrap()
    order = [item.value.id for item in items]
    assert (order[0], order[3]) == (1, 2)


def test_noise_list_order() -> None:
    """Should keep the order of the strings after many noisy operations."""
    noise_seed(3)
    systems = [
        alphabet(Noise.LOW),
        alphabet(Noise.HIGH),
        Staquia.default(noise=Noise.HIGH),
        Staquia.base36(noise=Noise.HIGH),
        Staquia.ascii(noise=Noise.HIGH),
    ]
    for system in systems:
        items: LexicalList[Value] = LexicalList(system)
        # A fresh generator for the operations of each system, like operations(9) in JavaScript
        random = Random(9)
        counter = 1
        for _ in range(10):
            items.append(Value(counter)).unwrap()
            counter += 1
        anchor = 1
        for _ in range(600):
            ids = [item.value.id for item in items]
            if random.next() < 0.1:
                if random.next() < 0.5:
                    items.append(Value(counter)).unwrap()
                else:
                    items.appendleft(Value(counter)).unwrap()
                counter += 1
            else:
                item_id = ids[int(random.next() * len(ids))]
                if item_id == anchor:
                    continue
                rest = [x for x in ids if x != item_id]
                index = rest.index(anchor) + 1
                before = rest[index] if index < len(rest) else None
                if isinstance(items.move(item_id, after=anchor, before=before), Ok):
                    anchor = item_id
                else:
                    items.repair(anchor).unwrap()
            assert_string_order(items)


def test_noise_collision_risk() -> None:
    """Should return a collision risk when the random digits don't fit whole."""
    noise_seed(11)
    system = Staquia.alphabet(ln=2, lz=4, threshold=0, noise=Noise.HIGH)
    low = system.start().unwrap()
    high = system.next(low).unwrap()
    seen = []
    for _ in range(40):
        result = system.core(low, high)
        if isinstance(result, Ok):
            position = result.value
        else:
            error = result.error
            if isinstance(error, SystemOverflowError):
                break
            assert isinstance(error, CollisionRiskError | ThresholdReachedError)
            if isinstance(error, CollisionRiskError):
                assert error.random < 2
                seen.append(error.random)
            assert isinstance(error.position, Position)
            position = error.position
        assert low < position < high
        assert str(low) < str(position) < str(high)
        high = position
    assert seen, "A collision risk was never returned."


def test_noise_rebalance() -> None:
    """Should space the positions again without noise."""
    items: LexicalList[Value] = LexicalList(alphabet(Noise.HIGH))
    for item_id in (1, 2, 3):
        items.append(Value(item_id)).unwrap()
    assert items.first is not None and len(items.first.position) == 7
    items.rebalance().unwrap()
    assert strings(items) == ["mmmmm!", "mmmmn!", "mmmmo!"]
