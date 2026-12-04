# Staquia

Staquia is a configurable, zero dependency, lexicographic **position** algorithm. It solves the reinsertion and sorting problem of long lists: every item stores a short `str` position, and sorting those strings gives the order of the list.

When an item is moved, only **its own** position changes, the surrounding items never need to be updated. This makes it ideal for lists and tables stored in a database, where reordering one row should mean writing one row.

> **_Note:_** The Python library is in development. It will create exactly the same positions as the [JavaScript](https://github.com/Nona9614/staquia-js) and [Rust](https://github.com/Nona9614/staquia-rust) libraries, so a Python server and a JavaScript app can share the same rows.

To have a full detailed explanation you can go to the [documentation site](https://nona9614.github.io/staquia-js/#view=get-started&lang=python).

## Running the tests

```bash
uv sync --locked
uv run pytest
uv run ruff check
uv run mypy
```

`tests/fixtures` holds the positions created by the JavaScript library (`positions.tsv`, `list.tsv`, `noise.tsv`): the Python library must create the same strings.
