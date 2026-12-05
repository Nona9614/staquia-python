"""Edge cases: the port of the JavaScript list specs (the Rust ``tests/list/edge_cases.rs``)."""

from dataclasses import dataclass

from staquia import Err, LexicalList
from tests.support.lists import (
    List,
    Value,
    assert_lexical_error,
    assert_links,
    create,
    new,
    positions,
    sort_by_position,
    system,
)


def test_lexical_list_repair_zero_id() -> None:
    """Should repair around an item with id 0 (a falsy id)."""
    items = create([0, 1, 2])
    items.move(2, after=0, before=1).unwrap()
    items.repair(2).unwrap()
    assert_links(items, [0, 2, 1])


def test_lexical_list_delete_after_zero_id() -> None:
    """Should delete the item after an item with id 0."""
    items = create([0, 1, 2])
    items.remove(1).unwrap()
    assert_links(items, [0, 2])


def test_lexical_list_delete_before_zero_id() -> None:
    """Should delete the item before an item with id 0."""
    items = create([1, 2, 0])
    items.remove(2).unwrap()
    assert_links(items, [1, 0])


def test_lexical_list_move_around_zero_id() -> None:
    """Should move an item next to an item with id 0."""
    items = create([0, 1, 2])
    items.move(2, after=0, before=1).unwrap()
    assert_links(items, [0, 2, 1])
    items.move(0, after=1).unwrap()
    assert_links(items, [2, 1, 0])


def test_lexical_list_string_ids() -> None:
    """Should work with string ids, including the empty string."""

    @dataclass
    class Named:
        id: str
        position: str = ""

    items: LexicalList[Named] = LexicalList(system())
    for name in ("", "a", "b", "c"):
        items.append(Named(name)).unwrap()
    items.remove("a").unwrap()
    items.move("", after="b", before="c").unwrap()
    items.appendleft(Named("d")).unwrap()
    assert [item.id for item in items] == ["d", "b", "", "c"]
    empty = items.get("")
    assert empty is not None
    assert (empty.previous, empty.next) == ("b", "c")


def test_lexical_list_move_writes_back() -> None:
    """Should write the new position back into the wrapped object on move."""
    items = create([1, 2, 3])
    position = str(items.move(3, after=1, before=2).unwrap().position)
    moved = items.get(3)
    assert moved is not None and moved.value.position == position


def test_lexical_list_sort_writes_back() -> None:
    """Should write the new positions back into the wrapped objects on sort."""
    items = create([1, 2, 3])
    items.sort(key=lambda value: value.id, reverse=True).unwrap()
    for item in items:
        assert item.value.position == str(item.position)


def test_lexical_list_move_changes_single_position() -> None:
    """Should only change the position of the moved item."""
    items = create([1, 2, 3, 4, 5])

    def stored(items: List) -> list[str]:
        return [found.value.position for i in range(1, 6) if (found := items.get(i)) is not None]

    for item_id, after, before in [(5, 1, 2), (1, 4, None), (3, 4, 1), (2, None, 5)]:
        old = stored(items)
        items.move(item_id, after=after, before=before).unwrap()
        new_positions = stored(items)
        for index, other in enumerate(range(1, 6)):
            changed = new_positions[index] != old[index]
            assert changed == (other == item_id)


def test_lexical_list_rebuild_from_stored_positions() -> None:
    """Should rebuild the same list from the stored positions sorted as strings."""
    items = create([1, 2, 3, 4, 5, 6])
    items.move(6, after=1, before=2).unwrap()  # 1 6 2 3 4 5
    items.move(2, before=1).unwrap()  # 2 1 6 3 4 5
    items.appendleft(Value(7)).unwrap()  # 7 2 1 6 3 4 5
    items.remove(4).unwrap()  # 7 2 1 6 3 5
    items.move(7, after=3, before=5).unwrap()  # 2 1 6 3 7 5
    items.move(1, after=6, before=3).unwrap()  # 2 6 1 3 7 5
    expected = [2, 6, 1, 3, 7, 5]
    assert_links(items, expected)
    # The rows of a database, ORDER BY position
    records = sorted((Value(item.value.id, item.value.position) for item in items), key=lambda row: row.position)
    reloaded = new()
    reloaded.set(records).unwrap()
    assert_links(reloaded, expected)


def test_lexical_list_threshold_and_rebalance() -> None:
    """Should fail without changes when a gap is exhausted and recover after sorting."""
    items = create([1, 2, 3])
    order = [1, 2, 3]
    for _ in range(500):
        first, last = items.first, items.last
        assert first is not None and last is not None
        before = positions(items)
        moved = items.move(last.id, after=first.id, before=first.next)
        if isinstance(moved, Err):
            assert_links(items, order)
            assert positions(items) == before, "A failed move must not change any position."
            assert moved.error.kind == "position"
            break
        order.remove(last.id)  # type: ignore[arg-type]
        order.insert(1, last.id)  # type: ignore[arg-type]
        assert_links(items, order)
    else:
        raise AssertionError("The gap was never exhausted.")
    sort_by_position(items)
    assert_links(items, order)
    first, last = items.first, items.last
    assert first is not None and last is not None
    items.move(last.id, after=first.id, before=first.next).unwrap()


def test_lexical_list_push_past_n_end() -> None:
    """Should fail without changes when pushing past the end of N and recover after sorting."""
    items = new()
    items.set([Value(1, "zzzy")]).unwrap()
    items.append(Value(2)).unwrap()
    assert items.last is not None and str(items.last.position) == "zzzz!"
    assert_lexical_error(items.append(Value(3)), "position")
    assert_links(items, [1, 2])
    sort_by_position(items)
    items.append(Value(3)).unwrap()
    assert_links(items, [1, 2, 3])


def test_lexical_list_unshift_past_n_start() -> None:
    """Should fail without changes when unshifting past the start of N and recover after sorting."""
    items = new()
    items.set([Value(1, "!!!a")]).unwrap()
    items.appendleft(Value(2)).unwrap()
    assert items.first is not None and str(items.first.position) == "!!!!!"
    assert_lexical_error(items.appendleft(Value(3)), "position")
    assert_links(items, [2, 1])
    sort_by_position(items)
    items.appendleft(Value(3)).unwrap()
    assert_links(items, [3, 2, 1])
