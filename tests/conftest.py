"""Shared helpers of the test suite."""

from collections.abc import Iterator
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def fixture_rows(name: str) -> Iterator[list[str]]:
    """Every row of a fixture created by the JavaScript library, split by tabs."""
    with (FIXTURES / name).open(encoding="utf-8", newline="\n") as file:
        for line in file:
            yield line.rstrip("\n").split("\t")
