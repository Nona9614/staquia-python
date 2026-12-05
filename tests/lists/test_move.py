"""Moving items: the port of the JavaScript list specs (the Rust ``tests/list/move_to.rs``), with the neighbors as
``after=`` (the item before) and ``before=`` (the item after)."""

import pytest

from tests.support.lists import assert_lexical_error, assert_links, create, positions


def test_lexical_list_move_missing() -> None:
    """Should fail to move an item that does not exist."""
    items = create([1, 2])
    assert_lexical_error(items.move(3, after=1, before=2), "not-found")
    assert_links(items, [1, 2])


def test_lexical_list_move_without_neighbors() -> None:
    """Should fail to move when no neighbor is provided."""
    items = create([1, 2])
    assert_lexical_error(items.move(1), "position")
    assert_links(items, [1, 2])


def test_lexical_list_move_missing_neighbor() -> None:
    """Should fail to move when a provided neighbor does not exist."""
    items = create([1, 2, 3])
    assert_lexical_error(items.move(1, after=5, before=6), "not-found")
    assert_lexical_error(items.move(1, after=3, before=6), "not-found")
    assert_lexical_error(items.move(3, after=5, before=1), "not-found")
    assert_links(items, [1, 2, 3])


def test_lexical_list_move_next_to_itself() -> None:
    """Should fail to move an item next to itself."""
    items = create([1, 2, 3])
    assert_lexical_error(items.move(2, after=2, before=3), "not-adjacent")
    assert_lexical_error(items.move(2, after=1, before=2), "not-adjacent")
    assert_links(items, [1, 2, 3])


def test_lexical_list_move_not_adjacent() -> None:
    """Should fail to move between two items that are not adjacent."""
    items = create([1, 2, 3, 4])
    before = positions(items)
    assert_lexical_error(items.move(4, after=1, before=3), "not-adjacent")
    assert_lexical_error(items.move(1, after=4, before=2), "not-adjacent")
    assert_lexical_error(items.move(2, after=3, before=1), "not-adjacent")
    assert_links(items, [1, 2, 3, 4])
    assert positions(items) == before, "A failed move must not change any position."


def test_lexical_list_move_single_neighbor_not_at_end() -> None:
    """Should fail to move to an end when the single neighbor is not at that end."""
    items = create([1, 2, 3])
    assert_lexical_error(items.move(3, after=1), "not-adjacent")
    assert_lexical_error(items.move(1, before=3), "not-adjacent")
    assert_links(items, [1, 2, 3])


def test_lexical_list_move_adjacent_after_unlink() -> None:
    """Should accept neighbors that are only adjacent once the item is unlinked."""
    items = create([1, 2, 3, 4])
    items.move(2, after=3, before=4).unwrap()
    assert_links(items, [1, 3, 2, 4])
    other = create([1, 2, 3])
    other.move(1, after=3).unwrap()
    assert_links(other, [2, 3, 1])


def test_lexical_list_move_same_place() -> None:
    """Should not change anything when moving an item to its current place."""
    items = create([1, 2, 3])
    second = items.get(2)
    assert second is not None
    position = str(second.position)
    items.move(2, after=1, before=3).unwrap()
    items.move(1, before=2).unwrap()
    items.move(3, after=2).unwrap()
    assert str(second.position) == position, "The position must not change."
    assert_links(items, [1, 2, 3])


def test_lexical_list_move_null_neighbors() -> None:
    """Should treat None neighbor ids as no neighbor."""
    items = create([1, 2, 3])
    items.move(3, after=None, before=1).unwrap()
    assert_links(items, [3, 1, 2])
    items.move(3, after=2, before=None).unwrap()
    assert_links(items, [1, 2, 3])


def test_lexical_list_move_last_to_front() -> None:
    """Should move the last item to the front."""
    items = create([1, 2, 3])
    item = items.move(3, before=1).unwrap()
    assert (item.previous, item.next) == (None, 1)
    assert_links(items, [3, 1, 2])


def test_lexical_list_move_first_to_end() -> None:
    """Should move the first item to the end."""
    items = create([1, 2, 3])
    item = items.move(1, after=3).unwrap()
    assert (item.previous, item.next) == (3, None)
    assert_links(items, [2, 3, 1])


@pytest.mark.parametrize(
    ("item_id", "after", "before", "expected"),
    [
        pytest.param(1, 2, 3, [2, 1, 3], id="first_to_middle: Should move the first item between two others"),
        pytest.param(3, 1, 2, [1, 3, 2], id="last_to_middle: Should move the last item between two others"),
    ],
)
def test_lexical_list_move_to_middle(item_id: int, after: int, before: int, expected: list[int]) -> None:
    items = create([1, 2, 3])
    items.move(item_id, after=after, before=before).unwrap()
    assert_links(items, expected)


def test_lexical_list_move_middle_to_ends() -> None:
    """Should move a middle item to both ends."""
    items = create([1, 2, 3, 4])
    items.move(2, before=1).unwrap()
    assert_links(items, [2, 1, 3, 4])
    items.move(3, after=4).unwrap()
    assert_links(items, [2, 1, 4, 3])


def test_lexical_list_move_swap_pair() -> None:
    """Should swap two items in a list of two."""
    items = create([1, 2])
    items.move(2, before=1).unwrap()
    assert_links(items, [2, 1])
    items.move(2, after=1).unwrap()
    assert_links(items, [1, 2])


def test_lexical_list_move_many() -> None:
    """Should keep the list consistent after many consecutive moves."""
    items = create([1, 2, 3, 4, 5])
    expected = [1, 2, 3, 4, 5]
    for item_id, after, before in [(5, None, 1), (1, 4, None), (3, 5, 2), (2, None, 5), (4, 5, 3), (1, 2, 5)]:
        items.move(item_id, after=after, before=before).unwrap()
        expected.remove(item_id)
        expected.insert(0 if after is None else expected.index(after) + 1, item_id)
        assert_links(items, expected)


def test_lexical_list_move_same_gap() -> None:
    """Should insert repeatedly at the same gap without breaking the order."""
    expected = list(range(1, 13))
    items = create(expected)
    for _ in range(10):
        last = items.last
        assert last is not None
        last_id = last.value.id
        items.move(last_id, after=expected[0], before=expected[1]).unwrap()
        expected.remove(last_id)
        expected.insert(1, last_id)
        assert_links(items, expected)


def test_lexical_list_move_keeps_selection() -> None:
    """Should keep the selection pointing to the moved item."""
    items = create([1, 2, 3])
    items.selected = 1
    items.move(1, after=3).unwrap()
    assert items.selected is items.last
    selected = items.selected
    assert selected is not None and selected.id == 1
