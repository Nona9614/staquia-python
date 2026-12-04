"""Repairing a full gap: the port of the JavaScript list specs (the Rust ``tests/list/repair.rs``)."""

from staquia import LexicalList, Staquia
from tests.support.lists import (
    Value,
    assert_lexical_error,
    assert_links,
    create,
    exhaust,
    ids,
    order,
    position,
    positions,
)


def test_lexical_list_repair() -> None:
    """Should repair an exhausted gap changing only the items near it."""
    items = create(list(range(1, 41)))
    previous, item_id = exhaust(items, 10, 11)
    before = order(items)
    affected = items.repair(previous).unwrap()
    assert 0 < len(affected) <= 17
    assert all(len(item.position) <= 6 for item in affected)
    assert_links(items, before)
    items.move(item_id, after=previous, before=11).unwrap()


def test_lexical_list_repair_spaced() -> None:
    """Should not change the positions that are already spaced."""
    expected = list(range(1, 41))
    items = create(expected)
    assert items.repair(20).unwrap() == []
    assert_links(items, expected)


def test_lexical_list_repair_at_an_end() -> None:
    """Should stack the positions from the other side when the window reaches an end."""
    items = create(list(range(1, 21)))
    previous, item_id = exhaust(items, 1, 2)
    before = order(items)
    affected = items.repair(previous).unwrap()
    assert affected
    # Stacked with previous from the item after the window: every position is as short as possible
    assert all(len(item.position) == 5 for item in affected)
    assert_links(items, before)
    items.move(item_id, after=previous, before=2).unwrap()


def test_lexical_list_repair_whole_list() -> None:
    """Should rebalance when the window covers the whole list."""
    items = create([1, 2, 3])
    items.move(3, after=1, before=2).unwrap()
    assert ids(items.repair(3).unwrap()) == [3, 2]
    assert_links(items, [1, 3, 2])
    assert positions(items) == [position(0), position(1), position(2)]


def test_lexical_list_repair_reach() -> None:
    """Should grow the window until the items fit."""
    items = create(list(range(1, 41)))
    previous, item_id = exhaust(items, 10, 11)
    before = order(items)
    items.repair(previous, 0).unwrap()
    assert_links(items, before)
    items.move(item_id, after=previous, before=11).unwrap()


def test_lexical_list_repair_not_found() -> None:
    """Should fail with 'not-found' when there is no item with the id."""
    items = create([1, 2])
    assert_lexical_error(items.repair(3), "not-found")
    assert_links(items, [1, 2])


def test_lexical_list_repair_without_room() -> None:
    """Should not change the list nor the objects when the system has no room to repair."""
    items: LexicalList[Value] = LexicalList(Staquia.create("!", "a", "c", 1, 3, 0.0))
    items.set([Value(1, "a!"), Value(2, "b!"), Value(3, "c!")]).unwrap()
    assert_lexical_error(items.repair(2), "position")
    assert_links(items, [1, 2, 3])
    assert positions(items) == ["a!", "b!", "c!"]


def test_lexical_list_destroy() -> None:
    """Should release every reference when cleared (JavaScript ``destroy``)."""
    items = create([1, 2])
    items.selected = 1
    items.clear()
    assert (items.first, items.last, items.selected) == (None, None, None)
