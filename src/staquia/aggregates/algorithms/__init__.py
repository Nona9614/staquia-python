"""The arithmetic of the positions, one algorithm per module.

Every function works with the digits of a system and keeps the exact semantics of the JavaScript and Rust ones, so
every language creates the same positions. The first argument is the system (only its ``base`` is used), so
``NumberSystem`` can mount them as its methods.
"""

from staquia.aggregates.algorithms.add import add
from staquia.aggregates.algorithms.after import after
from staquia.aggregates.algorithms.before import before
from staquia.aggregates.algorithms.between import between
from staquia.aggregates.algorithms.clean import clean
from staquia.aggregates.algorithms.compact_numbers import compact_numbers
from staquia.aggregates.algorithms.diverge import diverge
from staquia.aggregates.algorithms.divide import divide
from staquia.aggregates.algorithms.half import half
from staquia.aggregates.algorithms.resolve_overflow import resolve_overflow
from staquia.aggregates.algorithms.substract import substract

__all__ = [
    "add",
    "after",
    "before",
    "between",
    "clean",
    "compact_numbers",
    "diverge",
    "divide",
    "half",
    "resolve_overflow",
    "substract",
]
