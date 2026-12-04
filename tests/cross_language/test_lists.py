"""Replays ``tests/fixtures/list.tsv``: random list operations recorded by the JavaScript library, with the state of
the list after each one."""

from staquia import LexicalList, Staquia
from tests.conftest import fixture_rows
from tests.cross_language.support import Task, affected, optional_id, outcome, rows, state
from tests.cross_language.test_positions import system


def replay(items: LexicalList[Task], operation: str, arguments: str) -> str:
    match operation:
        case "push":
            return outcome(items.append(Task(int(arguments))))
        case "unshift":
            return outcome(items.appendleft(Task(int(arguments))))
        case "delete":
            return outcome(items.remove(int(arguments)))
        case "move":
            item, after, before = arguments.split(",")
            return outcome(items.move(int(item), after=optional_id(after), before=optional_id(before)))
        case "rebalance":
            return affected(items.rebalance())
        case "repair":
            item, reach = arguments.split(",")
            return affected(items.repair(int(item)) if not reach else items.repair(int(item), int(reach)))
        case "set" | "set_untrusted":
            return affected(items.set(rows(arguments), untrusted=operation == "set_untrusted"))
    raise AssertionError(operation)


def test_lists_match_javascript() -> None:
    failures = []
    total = 0
    current = ("", "")
    items: LexicalList[Task] = LexicalList(Staquia.default())
    for number, (index, scenario, operation, arguments, expected, expected_state) in enumerate(
        fixture_rows("list.tsv"), 1
    ):
        if current != (index, scenario):
            current = (index, scenario)
            items = LexicalList(Staquia(system(index)))
        total += 1
        result = replay(items, operation, arguments)
        actual_state = state(items)
        if (result, actual_state) != (expected, expected_state):
            failures.append(
                f"line {number}: system {index} scenario {scenario} {operation}({arguments})\n"
                f"  python: {result} [{actual_state}]\n  js:     {expected} [{expected_state}]"
            )
    assert not failures, f"{len(failures)} of {total} differ:\n" + "\n".join(failures[:10])
    assert total == 12_712
