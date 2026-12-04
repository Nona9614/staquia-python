"""The package can be imported and the cross-language fixtures are in place."""

import pytest

import staquia
from tests.conftest import FIXTURES, fixture_rows


def test_has_a_version() -> None:
    assert staquia.__version__ == "0.1.1"


@pytest.mark.parametrize("name", ["positions.tsv", "list.tsv", "noise.tsv"])
def test_fixtures_are_present(name: str) -> None:
    assert (FIXTURES / name).is_file()
    assert next(fixture_rows(name))
