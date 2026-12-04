"""The head and the tail: the port of the JavaScript list specs (the Rust ``tests/list/ends.rs``)."""

import pytest

from tests.support.lists import List, Value, assert_head, assert_links, assert_tail, create, new, position, positions


def test_lexical_list_head_of_empty_list() -> None:
    """The head of an empty list should be the start position."""
    assert str(new().head().unwrap()) == position(0)


@pytest.mark.parametrize("ids", [[1, 2], [1]], ids=["head_before_first", "head_single_item"])
def test_lexical_list_head(ids: list[int]) -> None:
    """The head should be the position before the first item."""
    assert_head(create(ids))


def set_rows() -> List:
    items = new()
    items.set([Value(1, "bbbb"), Value(2, "cccc")]).unwrap()
    return items


def test_lexical_list_head_after_set() -> None:
    """The head should be based on the positions given to set."""
    assert_head(set_rows())


def test_lexical_list_head_after_delete() -> None:
    """The head should follow the new first item after a delete."""
    items = create([1, 2, 3])
    items.remove(1).unwrap()
    assert_links(items, [2, 3])
    assert_head(items)


def test_lexical_list_head_after_move() -> None:
    """The head should follow the new first item after moves."""
    items = create([1, 2, 3])
    items.move(3, before=1).unwrap()
    assert_links(items, [3, 1, 2])
    assert_head(items)
    items.move(3, after=2).unwrap()
    assert_links(items, [1, 2, 3])
    assert_head(items)


@pytest.mark.parametrize("end", ["head", "tail"], ids=["head_is_read_only", "tail_is_read_only"])
def test_lexical_list_ends_are_read_only(end: str) -> None:
    """The head and the tail should not modify the list."""
    items = create([1, 2, 3])
    before = positions(items)
    getattr(items, end)().unwrap()
    getattr(items, end)().unwrap()
    assert_links(items, [1, 2, 3])
    assert positions(items) == before


def test_lexical_list_tail_of_empty_list() -> None:
    """The tail of an empty list should be the start position."""
    assert str(new().tail().unwrap()) == position(0)


def test_lexical_list_tail_after_last() -> None:
    """The tail should be the position after the last item."""
    items = create([1, 2])
    assert str(items.tail().unwrap()) == position(2)
    assert_tail(items)


def test_lexical_list_tail_single_item() -> None:
    """The tail should be after a single item."""
    assert_tail(create([1]))


def test_lexical_list_tail_after_set() -> None:
    """The tail should be based on the positions given to set."""
    assert_tail(set_rows())


def test_lexical_list_tail_after_delete() -> None:
    """The tail should follow the new last item after a delete."""
    items = create([1, 2, 3])
    items.remove(3).unwrap()
    assert_links(items, [1, 2])
    assert_tail(items)


def test_lexical_list_tail_after_move() -> None:
    """The tail should follow the new last item after moves."""
    items = create([1, 2, 3])
    items.move(1, after=3).unwrap()
    assert_links(items, [2, 3, 1])
    assert_tail(items)
    items.move(1, before=2).unwrap()
    assert_links(items, [1, 2, 3])
    assert_tail(items)
