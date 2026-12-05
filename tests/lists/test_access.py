"""Finding, selecting, indexing and removing: the port of the JavaScript list specs (the Rust
``tests/list/access.rs``), with ``find``, ``at`` and ``delete`` as ``get``, ``items[i]`` and ``remove``."""

import pytest

from tests.support.lists import Value, assert_lexical_error, assert_links, create, position


def test_lexical_list_find() -> None:
    """Should find existing items and return None for missing ones."""
    items = create([1, 2, 3])
    found = items.get(2)
    assert found is not None and found.id == 2
    assert items.get(4) is None
    assert 2 in items
    assert 4 not in items


def test_lexical_list_select() -> None:
    """Should select an item and clear the selection with a missing id."""
    items = create([1, 2, 3])
    items.selected = 2
    selected = items.selected
    assert selected is not None and selected.id == 2
    items.selected = 4
    assert items.selected is None
    items.selected = 1
    items.selected = None
    assert items.selected is None


def test_lexical_list_at() -> None:
    """Should return the item at the given index, also from the end."""
    items = create([10, 20, 30])
    assert [items[i].id for i in range(3)] == [10, 20, 30]
    assert [items[i].id for i in (-1, -2, -3)] == [30, 20, 10]


@pytest.mark.parametrize("index", [3, -4, 2**64])
def test_lexical_list_at_out_of_bounds(index: int) -> None:
    """Should raise IndexError for out of bounds indexes, like a Python list."""
    with pytest.raises(IndexError):
        create([10, 20, 30])[index]


@pytest.mark.parametrize("item_id", [3, None], ids=["delete_missing", "delete_null_id"])
def test_lexical_list_delete_missing(item_id: int | None) -> None:
    """Should fail to delete an item that does not exist."""
    items = create([1, 2])
    assert_lexical_error(items.remove(item_id), "not-found")
    assert_links(items, [1, 2])


@pytest.mark.parametrize(
    ("ids", "removed", "remaining"),
    [
        pytest.param([1], 1, [], id="delete_only_item"),
        pytest.param([1, 2, 3], 1, [2, 3], id="delete_first"),
        pytest.param([1, 2, 3], 3, [1, 2], id="delete_last"),
        pytest.param([1, 2, 3], 2, [1, 3], id="delete_middle"),
    ],
)
def test_lexical_list_delete(ids: list[int], removed: int, remaining: list[int]) -> None:
    items = create(ids)
    value = items.remove(removed).unwrap()
    assert value.id == removed
    assert_links(items, remaining)


def test_lexical_list_delete_all() -> None:
    """Should delete every item one by one."""
    items = create([1, 2, 3, 4, 5])
    remaining = [1, 2, 3, 4, 5]
    for item_id in (3, 1, 5, 2, 4):
        items.remove(item_id).unwrap()
        remaining.remove(item_id)
        assert_links(items, remaining)


def test_lexical_list_delete_twice() -> None:
    """Should not delete the same item twice."""
    items = create([1, 2])
    items.remove(1).unwrap()
    assert_lexical_error(items.remove(1), "not-found")
    assert_links(items, [2])


def test_lexical_list_delete_clears_the_selection() -> None:
    items = create([1, 2])
    items.selected = 1
    items.remove(1).unwrap()
    assert items.selected is None


def test_lexical_list_push_after_delete() -> None:
    """Should keep appending after the new last item once the tail is deleted."""
    items = create([1, 2, 3])
    items.remove(3).unwrap()
    assert str(items.append(Value(4)).unwrap().position) == position(2)
    assert_links(items, [1, 2, 4])


def test_lexical_list_push_after_emptied() -> None:
    """Should accept new items after the list was emptied."""
    items = create([1, 2])
    items.remove(1).unwrap()
    items.remove(2).unwrap()
    items.append(Value(3)).unwrap()
    items.append(Value(4)).unwrap()
    assert_links(items, [3, 4])
