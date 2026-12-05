"""Loading rows: the port of the JavaScript list specs (the Rust ``tests/list/set.rs``), with ``set_untrusted`` as
``set(rows, untrusted=True)``."""

import copy
from collections.abc import Hashable

import pytest

from staquia import LexicalItem, LexicalList
from tests.support.lists import Value, assert_lexical_error, assert_links, create, ids, new, position


def affected_ids(result: tuple[list[LexicalItem[Value]], LexicalList[Value]]) -> list[Hashable]:
    return ids(result[0])


def test_lexical_list_set() -> None:
    """Should build the list from an array of items."""
    items = new()
    items.set([Value(1, "aaaa"), Value(2, "bbbb"), Value(3, "cccc")]).unwrap()
    assert_links(items, [1, 2, 3])
    second = items.get(2)
    assert second is not None and str(second.position) == "bbbb!"


def test_lexical_list_set_trusted_result() -> None:
    """Should return no affected items and the list itself on trusted input."""
    items = new()
    affected, same = items.set([Value(1, "aaaa"), Value(2, "bbbb")]).unwrap()
    assert affected == []
    assert same is items
    assert len(items) == 2


def test_lexical_list_set_trusted_not_ordered() -> None:
    """Should reject positions out of order keeping the current content."""
    items = create([1, 2])
    values = [Value(7, "aaaa"), Value(8, "cccc"), Value(9, "bbbb")]
    untouched = copy.deepcopy(values)
    assert_lexical_error(items.set(values), "not-ordered")
    assert_links(items, [1, 2])
    assert values == untouched, "The values must not be modified."


def test_lexical_list_set_trusted_equal() -> None:
    """Should reject equal positions when trusted."""
    items = create([1])
    assert_lexical_error(items.set([Value(7, "bbbb"), Value(8, "bbbb!!")]), "not-ordered")
    assert_links(items, [1])


@pytest.mark.parametrize(
    "stored",
    [
        pytest.param("", id="trusted_invalid_position: empty"),
        pytest.param("bbbbzzzzzzzzzz", id="trusted_invalid_position: threshold"),
        pytest.param("¼¼¼¼¿!", id="trusted_foreign_characters"),
    ],
)
def test_lexical_list_set_trusted_invalid_position(stored: str) -> None:
    """Should reject empty or invalid positions when trusted keeping the current content."""
    items = create([1])
    values = [Value(7, "aaaa"), Value(8, stored)]
    assert_lexical_error(items.set(values), "position")
    assert_links(items, [1])
    assert values[0].position == "aaaa", "The values must not be modified."


def test_lexical_list_set_untrusted_foreign_characters() -> None:
    """Should repair positions with characters of another system when untrusted."""
    items = new()
    rows = [Value(1, "¼¼¼¼¼!"), Value(2, "bbbb"), Value(3, "aaAa")]
    assert affected_ids(items.set(rows, untrusted=True).unwrap()) == [1, 3]
    assert_links(items, [2, 1, 3])


def test_lexical_list_set_untrusted_sorted() -> None:
    """Should not affect any item on sorted untrusted input."""
    items = new()
    assert affected_ids(items.set([Value(1, "aaaa"), Value(2, "bbbb")], untrusted=True).unwrap()) == []
    assert_links(items, [1, 2])


def test_lexical_list_set_untrusted_out_of_order() -> None:
    """Should sort untrusted input by position without changing any position."""
    items = new()
    rows = [Value(1, "cccc"), Value(2, "aaaa"), Value(3, "dddd"), Value(4, "bbbb")]
    assert affected_ids(items.set(rows, untrusted=True).unwrap()) == []
    assert_links(items, [2, 4, 1, 3])


def test_lexical_list_set_untrusted_equal() -> None:
    """Should keep the first equal position and repair the others right after it."""
    items = new()
    rows = [Value(1, "aaaa"), Value(2, "bbbb"), Value(3, "bbbb"), Value(4, "bbbb!!"), Value(5, "cccc")]
    affected, _ = items.set(rows, untrusted=True).unwrap()
    assert ids(affected) == [3, 4]
    for item in affected:
        assert item.value.position == str(item.position)
    assert_links(items, [1, 2, 3, 4, 5])


def test_lexical_list_set_untrusted_missing_positions() -> None:
    """Should append empty and invalid positions at the end in the incoming order."""
    items = new()
    rows = [Value(1, ""), Value(2, "bbbb"), Value(3, "bbbbzzzzzzzzzz"), Value(4, "aaaa")]
    assert affected_ids(items.set(rows, untrusted=True).unwrap()) == [1, 3]
    assert_links(items, [4, 2, 1, 3])


def test_lexical_list_set_untrusted_no_positions() -> None:
    """Should give positions from the start when none is valid."""
    items = new()
    assert affected_ids(items.set([Value(1), Value(2), Value(3)], untrusted=True).unwrap()) == [1, 2, 3]
    assert_links(items, [1, 2, 3])
    assert items.first is not None and str(items.first.position) == position(0)


def test_lexical_list_set_untrusted_many_equal() -> None:
    """Should repair many equal positions keeping them short."""
    rows = [Value(i, "bbbb") for i in range(31)] + [Value(31, "bbbc")]
    items = new()
    affected, _ = items.set(rows, untrusted=True).unwrap()
    assert len(affected) == 30
    assert_links(items, [row.id for row in rows])


def test_lexical_list_set_untrusted_respace() -> None:
    """Should space every position again when there is no room to repair."""
    items = new()
    assert affected_ids(items.set([Value(1, "zzzz"), Value(2, "zzzz")], untrusted=True).unwrap()) == [1, 2]
    assert_links(items, [1, 2])
    assert items.first is not None and str(items.first.position) == position(0)


@pytest.mark.parametrize(
    ("rows", "kind"),
    [
        pytest.param([Value(7, "aaaa"), Value(7, "bbbb")], "duplicate-id", id="duplicated"),
        pytest.param([Value(7, "aaaa"), Value(None, "bbbb")], "invalid-id", id="None"),
    ],
)
def test_lexical_list_set_untrusted_invalid_ids(rows: list[Value], kind: str) -> None:
    """Should still reject invalid or duplicated ids when untrusted."""
    items = create([1])
    assert_lexical_error(items.set(rows, untrusted=True), kind)
    assert_links(items, [1])


def test_lexical_list_set_replaces() -> None:
    """Should replace the previous content when setting a new array."""
    items = create([1, 2, 3])
    items.set([Value(7, "aaaa"), Value(8, "bbbb")]).unwrap()
    assert_links(items, [7, 8])
    assert 1 not in items


def test_lexical_list_set_empty() -> None:
    """Should empty the list when setting an empty array."""
    items = create([1, 2, 3])
    items.set([]).unwrap()
    assert_links(items, [])


def test_lexical_list_set_invalid_id() -> None:
    """Should reject an array with a None id keeping the current content."""
    items = create([1, 2])
    assert_lexical_error(items.set([Value(7, "aaaa"), Value(None, "bbbb")]), "invalid-id")
    assert_links(items, [1, 2])


def test_lexical_list_set_takes_any_iterable() -> None:
    """A generator (or a Django QuerySet) works like a list."""
    items = new()
    items.set(Value(i, p) for i, p in [(1, "aaaa"), (2, "bbbb")]).unwrap()
    assert_links(items, [1, 2])


def test_lexical_list_set_then_mutate() -> None:
    """Should allow push, delete and move after setting an array."""
    items = new()
    items.set([Value(1, "aaaa"), Value(2, "bbbb")]).unwrap()
    items.append(Value(3)).unwrap()
    assert_links(items, [1, 2, 3])
    items.move(3, before=1).unwrap()
    assert_links(items, [3, 1, 2])
    items.remove(1).unwrap()
    assert_links(items, [3, 2])


def test_lexical_list_clear() -> None:
    """Should clear every item from the list."""
    items = create([1, 2, 3])
    items.clear()
    assert_links(items, [])
    items.append(Value(4)).unwrap()
    assert_links(items, [4])
