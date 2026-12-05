"""Helpers of the list tests: the port of the Rust ``tests/list/main.rs`` (the JavaScript list specs)."""

from __future__ import annotations

import itertools
from collections.abc import Hashable
from dataclasses import dataclass
from typing import Any

from staquia import Err, LexicalError, LexicalItem, LexicalList, Ok, Result, Staquia


@dataclass
class Value:
    id: Any
    position: str = ""


List = LexicalList[Value]


def system() -> Staquia:
    return Staquia.create("!", "a", "z", 4, 12, 0.15)


def new() -> List:
    return LexicalList(system())


def create(ids: list[int]) -> List:
    items = new()
    for item_id in ids:
        items.append(Value(item_id)).unwrap()
    return items


def position(offset: int) -> str:
    """The position string ``offset`` places after ``start``."""
    sut = system()
    current = sut.start().unwrap()
    for _ in range(offset):
        current = sut.next(current).unwrap()
    return str(current)


def assert_lexical_error(result: Result[Any, LexicalError], expected: str) -> None:
    assert isinstance(result, Err), f"A failure of type '{expected}' was expected but the operation succeeded."
    assert result.error.kind == expected


def ids(items: list[LexicalItem[Value]]) -> list[Hashable]:
    return [item.id for item in items]


def positions(items: List) -> list[str]:
    return [str(item.position) for item in items]


def order(items: List) -> list[Hashable]:
    return [item.value.id for item in items]


def assert_links(items: List, expected: list[Any]) -> None:
    """The links, the iteration in both directions, the indexes and the order of the positions agree."""
    assert len(items) == len(expected)
    if not expected:
        assert items.first is None
        assert items.last is None
        assert list(items) == []
        return
    first, last = items.first, items.last
    assert first is not None and last is not None
    assert (first.id, last.id) == (expected[0], expected[-1])
    assert first.previous is None
    assert last.next is None
    forward: list[Hashable] = []
    walker = items.first
    while walker is not None and len(forward) <= len(expected):
        forward.append(walker.id)
        walker = None if walker.next is None else items.get(walker.next)
    assert forward == expected, "Forward traversal does not match."
    backward: list[Hashable] = []
    walker = items.last
    while walker is not None and len(backward) <= len(expected):
        backward.append(walker.id)
        walker = None if walker.previous is None else items.get(walker.previous)
    assert backward[::-1] == expected, "Backward traversal does not match."
    assert ids(list(items)) == expected
    assert ids(list(reversed(items))) == expected[::-1]
    for index, item_id in enumerate(expected):
        assert items[index].id == item_id
        assert items[index - len(expected)].id == item_id
    every = list(items)
    for item in every:
        assert item.value.position == str(item.position), "The value must hold the position of its item."
    for left, right in itertools.pairwise(every):
        assert str(left.position) < str(right.position)
        assert left.position < right.position


def sort_by_position(items: List) -> None:
    items.sort(key=lambda value: value.position).unwrap()


def assert_head(items: List) -> None:
    first = items.first
    assert first is not None
    head = items.head().unwrap()
    assert head == system().previous(first.position).unwrap()
    assert head < first.position
    assert str(head) < str(first.position)


def assert_tail(items: List) -> None:
    last = items.last
    assert last is not None
    tail = items.tail().unwrap()
    assert tail == system().next(last.position).unwrap()
    assert last.position < tail
    assert str(last.position) < str(tail)


def exhaust(items: List, anchor: int, following: int) -> tuple[int, int]:
    """Moves new items into the gap after ``anchor`` until it is full: the last item placed and the one that failed."""
    previous = anchor
    for item_id in range(1000, 2000):
        items.append(Value(item_id)).unwrap()
        moved = items.move(item_id, after=previous, before=following)
        if not isinstance(moved, Ok):
            assert moved.error.kind == "position"
            return previous, item_id
        previous = item_id
    raise AssertionError("The gap was never exhausted.")


class Random:
    """mulberry32, the generator of the JavaScript tests."""

    def __init__(self, seed: int) -> None:
        self.state = seed & 0xFFFFFFFF

    def next(self) -> float:
        self.state = (self.state + 0x6D2B79F5) & 0xFFFFFFFF
        seed = self.state
        t = _imul(seed ^ (seed >> 15), 1 | seed)
        t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4_294_967_296

    def pick(self, values: list[int]) -> int:
        return values[int(self.next() * len(values))]


def _imul(a: int, b: int) -> int:
    return (a * b) & 0xFFFFFFFF
