"""Sorting and rebalancing: the port of the JavaScript list specs (the Rust ``tests/list/sort.rs``), with Python's
``sort(key=, reverse=)`` instead of a comparator."""

import pytest

from staquia import LexicalList, Staquia
from tests.support.lists import (
    Value,
    assert_lexical_error,
    assert_links,
    create,
    ids,
    new,
    position,
    positions,
    sort_by_position,
)


def no_room() -> LexicalList[Value]:
    """N has one digit from "a" to "c": sorting has room for "b!" and "c!" only."""
    items: LexicalList[Value] = LexicalList(Staquia.create("!", "a", "c", 1, 3, 0.0))
    items.set([Value(1, "a!"), Value(2, "b!"), Value(3, "c!")]).unwrap()
    return items


def test_lexical_list_sort_empty() -> None:
    """Should sort an empty list without errors."""
    items = new()
    assert items.sort(key=lambda value: value.id).unwrap() == ([], [])
    assert_links(items, [])


def test_lexical_list_sort_already_sorted() -> None:
    """Should not affect any item when the list is already sorted."""
    items = create([1, 2, 3])
    affected, every = items.sort(key=lambda value: value.id).unwrap()
    assert affected == []
    assert ids(every) == [1, 2, 3]
    assert_links(items, [1, 2, 3])


@pytest.mark.parametrize(
    "arguments",
    [
        pytest.param({"key": lambda value: value.id, "reverse": True}, id="reverse with a key"),
        pytest.param({"key": lambda value: -value.id}, id="a descending key"),
        pytest.param({"reverse": True}, id="reverse without a key"),
    ],
)
def test_lexical_list_sort_reverse(arguments: dict[str, object]) -> None:
    """Should reverse the list, relinking items and reporting changed positions."""
    items = create([1, 2, 3])
    affected, every = items.sort(**arguments).unwrap()  # type: ignore[arg-type]
    assert ids(affected) == [3, 1]
    assert ids(every) == [3, 2, 1]
    assert_links(items, [3, 2, 1])
    assert positions(items) == [position(0), position(1), position(2)]


def test_lexical_list_sort_is_stable() -> None:
    items = create([1, 2, 3, 4])
    items.sort(key=lambda value: value.id % 2).unwrap()
    assert_links(items, [2, 4, 1, 3])


def test_lexical_list_sort_after_moves() -> None:
    """Should normalize positions after moves when sorting by position."""
    items = create([1, 2, 3, 4])
    items.move(4, after=1, before=2).unwrap()
    items.move(1, after=3).unwrap()
    assert_links(items, [4, 2, 3, 1])
    sort_by_position(items)
    assert_links(items, [4, 2, 3, 1])
    assert positions(items) == [position(i) for i in range(4)]


@pytest.mark.parametrize(
    "operation",
    [
        pytest.param(lambda items: items.sort(key=lambda value: value.id, reverse=True), id="sort_without_room"),
        pytest.param(lambda items: items.rebalance(), id="rebalance_without_room"),
    ],
)
def test_lexical_list_sort_without_room(operation: object) -> None:
    """Should not change the list nor the objects when the system has no room to sort."""
    items = no_room()
    assert_lexical_error(operation(items), "position")  # type: ignore[operator]
    assert_links(items, [1, 2, 3])
    assert positions(items) == ["a!", "b!", "c!"]
    assert [item.value.position for item in items] == ["a!", "b!", "c!"]


@pytest.mark.parametrize(("first", "last", "ln"), [("a", "c", 1), ("a", "c", 2), ("a", "d", 2), ("a", "b", 3)])
def test_lexical_list_sort_up_to_the_room(first: str, last: str, ln: int) -> None:
    """Should sort exactly as many items as the system has room for."""
    system = Staquia.create("!", first, last, ln, 3, 0.0)
    room = 1
    current = system.start().unwrap()
    while (following := system.next(current)).ok:
        current = following.unwrap()
        room += 1

    def create_list(count: int) -> LexicalList[Value]:
        items: LexicalList[Value] = LexicalList(system)
        for item_id in range(1, count + 1):
            items.append(Value(item_id)).unwrap()
        return items

    fits = create_list(room)
    fits.sort(key=lambda value: value.id, reverse=True).unwrap()
    assert fits.first is not None and fits.first.id == room
    # One more item fits with appendleft (which stacks before the start) but not in a sort
    unshifted = create_list(room)
    unshifted.appendleft(Value(room + 1)).unwrap()
    before = positions(unshifted)
    assert_lexical_error(unshifted.sort(key=lambda value: value.id, reverse=True), "position")
    assert positions(unshifted) == before


def test_lexical_list_rebalance() -> None:
    """Should rebalance keeping the order and report only the changed positions."""
    items = create([1, 2, 3])
    items.move(3, after=1, before=2).unwrap()
    assert_links(items, [1, 3, 2])
    affected, _ = items.rebalance().unwrap()
    # The first item keeps the start position so it must not be reported
    assert ids(affected) == [3, 2]
    assert_links(items, [1, 3, 2])
    assert positions(items) == [position(0), position(1), position(2)]
