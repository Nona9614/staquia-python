"""Lexicographic positions for lists users reorder: move an item, save one row.

Every item stores a short position string, and sorting those strings gives the order of the list. When an item is moved
only its own position changes, so a reordered list stored in a database writes one row. The same positions as the
JavaScript library and the Rust crate.

>>> from dataclasses import dataclass
>>> from staquia import Err, LexicalList, Ok, Staquia
>>> @dataclass
... class Task:
...     id: int
...     position: str = ""
>>> tasks = LexicalList(Staquia.alphabet(noise="off"))
>>> for task_id in (1, 2, 3):
...     added = tasks.append(Task(task_id))
...     if not added.ok:
...         print(added.error)
>>> match tasks.move(3, after=1, before=2):
...     case Ok(moved):
...         print(moved.value)  # the only row to save
...     case Err(error):
...         print(error)
Task(id=3, position='mmmmmn')

Start with ``Staquia`` (a number system and its positions) and ``LexicalList`` (a list that keeps the positions of your
objects in sync). The guides are at https://nona9614.github.io/staquia/ and the source at
https://github.com/Nona9614/staquia-python.
"""

from staquia.aggregates.noise.random import noise_seed
from staquia.entities.position import Position
from staquia.entities.staquia import Staquia
from staquia.enums import Direction, Noise
from staquia.errors import (
    CollisionRiskError,
    CreateError,
    InvalidCharacterError,
    LexicalError,
    LexicalErrorKind,
    PositionError,
    StaquiaError,
    SystemMismatchError,
    SystemOverflowError,
    ThresholdReachedError,
)
from staquia.lists.item import Item, LexicalItem
from staquia.lists.lexical_list import LexicalList
from staquia.result import Err, Ok, Result

__version__ = "0.2.1"

# In the order of the API reference: the entry points first, then the results, the noise and the errors
__all__ = [  # noqa: RUF022
    "Staquia",
    "LexicalList",
    "LexicalItem",
    "Item",
    "Position",
    "Result",
    "Ok",
    "Err",
    "Noise",
    "noise_seed",
    "Direction",
    "StaquiaError",
    "CreateError",
    "PositionError",
    "SystemOverflowError",
    "ThresholdReachedError",
    "CollisionRiskError",
    "SystemMismatchError",
    "InvalidCharacterError",
    "LexicalError",
    "LexicalErrorKind",
]
