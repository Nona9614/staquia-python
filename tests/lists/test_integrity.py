"""Ids, selection and random operations: the port of the JavaScript list specs (the Rust
``tests/list/integrity.rs``)."""

from staquia import Ok
from tests.support.lists import Random, Value, assert_lexical_error, assert_links, create, new, sort_by_position


def test_lexical_list_randomized() -> None:
    """Should keep the list consistent against a reference array on random operations."""
    random = Random(0x5EED)
    items = new()
    reference: list[int] = []
    next_id = 0
    for _ in range(400):
        roll = random.next()
        if len(reference) < 2 or roll < 0.25:
            items.append(Value(next_id)).unwrap()
            reference.append(next_id)
            next_id += 1
        elif roll < 0.45:
            items.appendleft(Value(next_id)).unwrap()
            reference.insert(0, next_id)
            next_id += 1
        elif roll < 0.6:
            item_id = random.pick(reference)
            items.remove(item_id).unwrap()
            reference.remove(item_id)
        else:
            item_id = random.pick(reference)
            others = [other for other in reference if other != item_id]
            gap = int(random.next() * (len(others) + 1))
            after = others[gap - 1] if gap > 0 else None
            before = others[gap] if gap < len(others) else None
            moved = items.move(item_id, after=after, before=before)
            if isinstance(moved, Ok):
                reference = [*others[:gap], item_id, *others[gap:]]
            else:
                assert moved.error.kind == "position"
                assert_links(items, reference)
                sort_by_position(items)
        assert_links(items, reference)


def test_lexical_list_push_duplicate_id() -> None:
    """Should reject pushing an id that already exists."""
    items = create([1, 2])
    assert_lexical_error(items.append(Value(1)), "duplicate-id")
    assert_links(items, [1, 2])


def test_lexical_list_unshift_duplicate_id() -> None:
    """Should reject unshifting an id that already exists."""
    items = create([1, 2])
    assert_lexical_error(items.appendleft(Value(2)), "duplicate-id")
    assert_links(items, [1, 2])


def test_lexical_list_set_duplicate_id() -> None:
    """Should reject setting an array with duplicated ids keeping the current content."""
    items = create([1, 2])
    assert_lexical_error(items.set([Value(7, "aaaa"), Value(7, "bbbb")]), "duplicate-id")
    assert_links(items, [1, 2])


def test_lexical_list_reuse_deleted_id() -> None:
    """Should accept an id again once its item was deleted."""
    items = create([1, 2])
    items.remove(1).unwrap()
    items.append(Value(1)).unwrap()
    assert_links(items, [2, 1])


def test_lexical_list_delete_clears_selection() -> None:
    """Should clear the selection when the selected item is deleted."""
    items = create([1, 2])
    items.selected = 2
    items.remove(2).unwrap()
    assert items.selected is None


def test_lexical_list_delete_keeps_other_selection() -> None:
    """Should keep the selection when another item is deleted."""
    items = create([1, 2])
    items.selected = 2
    items.remove(1).unwrap()
    selected = items.selected
    assert selected is not None and selected.id == 2


def test_lexical_list_clear_and_set_clear_selection() -> None:
    """Should clear the selection when the list is cleared or replaced."""
    items = create([1, 2])
    items.selected = 1
    items.clear()
    assert items.selected is None, "clear() must remove the selection."
    items.append(Value(1)).unwrap()
    items.selected = 1
    items.set([Value(1, "aaaa")]).unwrap()
    assert items.selected is None, "set() must remove the selection."
