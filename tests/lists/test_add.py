"""Adding items: the port of the JavaScript list specs (the Rust ``tests/list/add.rs``), with ``push`` and
``unshift`` named ``append`` and ``appendleft``."""

import pytest

from staquia import LexicalError
from tests.support.lists import Value, assert_lexical_error, assert_links, create, new, position, system


def test_lexical_list_new_is_empty() -> None:
    """A new list should be empty."""
    items = new()
    assert_links(items, [])
    assert items.selected is None
    with pytest.raises(IndexError):
        items[0]


def test_lexical_list_push_item_to_empty_list() -> None:
    """Should push a single item to an empty list."""
    items = new()
    value = Value(1)
    item = items.append(value).unwrap()
    assert item.id == 1
    assert str(item.position) == position(0)
    assert value.position == position(0), "The position must be written back into the value."
    assert (item.previous, item.next) == (None, None)
    assert_links(items, [1])


def test_lexical_list_push_multiple_items() -> None:
    """Should push multiple items, linking them in both directions."""
    items = create([1, 2, 3])
    first, second, third = (items.get(i) for i in (1, 2, 3))
    assert first is not None and second is not None and third is not None
    assert (first.previous, first.next) == (None, 2)
    assert (second.previous, second.next) == (1, 3)
    assert (third.previous, third.next) == (2, None)
    assert [str(i.position) for i in (first, second, third)] == [position(0), position(1), position(2)]
    assert_links(items, [1, 2, 3])


def test_lexical_list_push_ignores_incoming_position() -> None:
    """Should ignore the incoming position and always append at the tail."""
    items = create([1])
    assert str(items.append(Value(2, "aaaa")).unwrap().position) == position(1)
    assert_links(items, [1, 2])


def test_lexical_list_push_many_items() -> None:
    """Should push many items keeping the list consistent."""
    ids = list(range(1, 51))
    assert_links(create(ids), ids)


def test_lexical_list_push_invalid_id() -> None:
    """Should reject items with a None id, leaving the list unchanged."""
    items = create([1])
    assert_lexical_error(items.append(Value(None)), "invalid-id")
    assert_lexical_error(items.append(Value(1)), "duplicate-id")
    assert_links(items, [1])


def test_lexical_list_unshift_item_to_empty_list() -> None:
    """Should unshift a single item to an empty list."""
    items = new()
    value = Value(1)
    item = items.appendleft(value).unwrap()
    assert str(item.position) == position(0)
    assert value.position == position(0)
    assert (item.previous, item.next) == (None, None)
    assert_links(items, [1])


def test_lexical_list_unshift_multiple_items() -> None:
    """Should unshift multiple items, linking them in both directions."""
    items = new()
    for item_id in (1, 2, 3):
        items.appendleft(Value(item_id)).unwrap()
    first, second, third = (items.get(i) for i in (1, 2, 3))
    assert first is not None and second is not None and third is not None
    assert (third.previous, third.next) == (None, 2)
    assert (second.previous, second.next) == (3, 1)
    assert (first.previous, first.next) == (2, None)
    assert_links(items, [3, 2, 1])


def test_lexical_list_unshift_ignores_incoming_position() -> None:
    """Should ignore the incoming position and always insert at the head."""
    items = create([1])
    first = items.get(1)
    assert first is not None
    expected = str(system().previous(first.position).unwrap())
    assert str(items.appendleft(Value(2, "zzzz")).unwrap().position) == expected
    assert_links(items, [2, 1])


def test_lexical_list_unshift_many_items() -> None:
    """Should unshift many items keeping the list consistent."""
    items = new()
    for item_id in range(1, 51):
        items.appendleft(Value(item_id)).unwrap()
    assert_links(items, list(range(50, 0, -1)))


def test_lexical_list_unshift_and_push() -> None:
    """Should mix push and unshift keeping the list consistent."""
    items = new()
    items.append(Value(1)).unwrap()
    items.appendleft(Value(2)).unwrap()
    items.append(Value(3)).unwrap()
    items.appendleft(Value(4)).unwrap()
    assert_links(items, [4, 2, 1, 3])


def test_lexical_list_unshift_after_mutations() -> None:
    """Should keep unshifting after the first item is deleted or moved."""
    items = create([1, 2, 3])
    items.remove(1).unwrap()
    items.appendleft(Value(4)).unwrap()
    assert_links(items, [4, 2, 3])
    items.move(3, before=4).unwrap()
    items.appendleft(Value(5)).unwrap()
    assert_links(items, [5, 3, 4, 2])


def test_lexical_list_unshift_after_emptied() -> None:
    """Should accept unshifted items after the list was emptied."""
    items = create([1])
    items.remove(1).unwrap()
    items.appendleft(Value(2)).unwrap()
    items.appendleft(Value(3)).unwrap()
    assert_links(items, [3, 2])


def test_lexical_list_unshift_invalid_id() -> None:
    """Should reject unshifted items with a None or repeated id, leaving the list unchanged."""
    items = create([1])
    assert_lexical_error(items.appendleft(Value(None)), "invalid-id")
    assert_lexical_error(items.appendleft(Value(1)), "duplicate-id")
    assert isinstance(items.appendleft(Value(1)).error, LexicalError)  # type: ignore[union-attr]
    assert_links(items, [1])
