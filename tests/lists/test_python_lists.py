"""Python-only behavior of LexicalList: the sequence protocol, typing and the shapes of the results."""

from dataclasses import dataclass

import pytest

from staquia import LexicalList, Staquia
from tests.support.lists import Value, assert_links, create


def test_the_list_is_a_sequence() -> None:
    items = create([1, 2, 3])
    assert len(items) == 3
    assert bool(items)
    assert not LexicalList(Staquia.alphabet())
    assert [item.id for item in items] == [1, 2, 3]
    assert [item.id for item in reversed(items)] == [3, 2, 1]
    assert (items[0].id, items[-1].id, items[1].id) == (1, 3, 2)
    assert 2 in items and 9 not in items
    assert repr(items).startswith("LexicalList([LexicalItem(id=1, position=Position(")


def test_a_failed_operation_unwraps_to_an_exception() -> None:
    items = create([1])
    with pytest.raises(Exception, match="already exists"):
        items.append(Value(1)).unwrap()


def test_any_object_with_id_and_position_works() -> None:
    """Like a Django or SQLAlchemy model: the list only reads ``id`` and writes ``position``."""

    class Model:
        def __init__(self, pk: int) -> None:
            self.pk = pk
            self.position = ""

        @property
        def id(self) -> int:
            return self.pk

    items: LexicalList[Model] = LexicalList(Staquia.alphabet(noise="off"))
    model = Model(5)
    items.append(model).unwrap()
    assert model.position == "mmmmm!"


def test_repair_and_rebalance_return_shapes() -> None:
    """``repair`` returns the affected items, ``sort`` and ``rebalance`` the affected items and every item."""
    items = create([1, 2, 3])
    items.move(3, after=1, before=2).unwrap()
    affected, every = items.rebalance().unwrap()
    assert [item.id for item in every] == [1, 3, 2]
    assert [item.id for item in affected] == [3, 2]
    assert items.repair(3).unwrap() == []


def test_the_value_keeps_its_own_class() -> None:
    @dataclass
    class Task:
        id: int
        title: str
        position: str = ""

    items: LexicalList[Task] = LexicalList(Staquia.alphabet(noise="off"))
    task = items.append(Task(1, "Write")).unwrap().value
    assert task.title == "Write"
    assert_links(create([1]), [1])
