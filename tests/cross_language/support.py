"""Helpers of the list replays: the task rows of the fixtures and the encoders of their results."""

from dataclasses import dataclass
from typing import Any

from staquia import LexicalError, LexicalItem, LexicalList, Ok, Result


@dataclass
class Task:
    id: int
    position: str = ""


def outcome(result: Result[Any, LexicalError]) -> str:
    """``ok``, or the kind of the error, like the JavaScript ``kind``."""
    return "ok" if isinstance(result, Ok) else f"err:{result.error.kind}"


def affected(result: Result[Any, LexicalError]) -> str:
    """The sorted ids of the affected items, or the kind of the error."""
    if not isinstance(result, Ok):
        return f"err:{result.error.kind}"
    items: list[LexicalItem[Task]] = result.value[0] if isinstance(result.value, tuple) else result.value
    return "ok:" + ",".join(str(i) for i in sorted(item.value.id for item in items))


def state(items: LexicalList[Task]) -> str:
    """The ids and positions of the list; the value always holds the same position as the item."""
    for item in items:
        assert item.value.position == str(item.position)
    return ",".join(f"{item.value.id}={item.position}" for item in items)


def rows(arguments: str) -> list[Task]:
    if not arguments:
        return []
    return [Task(int(row.split("=", 1)[0]), row.split("=", 1)[1]) for row in arguments.split(",")]


def optional_id(text: str) -> int | None:
    return int(text) if text else None
