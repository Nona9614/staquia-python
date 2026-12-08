<img src="https://nona9614.github.io/staquia/brand/staquia.svg" alt="" width="72" align="right" />

# staquia

[![PyPI](https://img.shields.io/pypi/v/staquia.svg)](https://pypi.org/project/staquia/)
[![CI](https://github.com/Nona9614/staquia-python/actions/workflows/ci.yml/badge.svg)](https://github.com/Nona9614/staquia-python/actions/workflows/ci.yml)
[![API](https://img.shields.io/badge/API-reference-blue.svg)](https://nona9614.github.io/staquia-python/staquia.html)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](#install)
![dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![typed](https://img.shields.io/badge/types-included-blue.svg)
[![license](https://img.shields.io/badge/license-MIT-blue.svg)](#license)

Short lexicographic positions for ordered lists: moving an item writes one row.

- Zero dependencies, pure Python, fully typed (`py.typed`, checked with strict mypy).
- Nothing raises: every operation returns an `Ok` or an `Err` you can `match`.
- The same positions in all seven languages, checked with more than 50,000 recorded operations.

Staquia is a configurable, zero dependency, lexicographic **position** algorithm. It solves the reinsertion and sorting problem of long lists: every item stores a short string position, and sorting those strings gives the order of the list.

When an item is moved, only **its own** position changes, the surrounding items never need to be updated. This makes it ideal for lists and tables stored in a database, where reordering one row should mean writing one row.

To have a full detailed explanation you can go to the [documentation site](https://nona9614.github.io/staquia/#view=get-started&lang=python) (how positions work, using them in a database, error handling), and every class and function is in the [API reference](https://nona9614.github.io/staquia-python/staquia.html).

<!-- stq:begin libraries -->
This package is the Python version of Staquia, which exists in seven languages. For the same system and operations all of them create **the same positions**, so a Python server can read and write the positions stored by a JavaScript app. The tests of the repository replay more than 50,000 operations recorded with the JavaScript library and assert the same strings.

| Language | Package | Latest version |
| -------- | ------- | -------------- |
| JavaScript | [staquia on npm](https://www.npmjs.com/package/staquia) | [![latest JavaScript version](https://img.shields.io/npm/v/staquia?label=npm)](https://www.npmjs.com/package/staquia) |
| Rust | [staquia on crates.io](https://crates.io/crates/staquia) | [![latest Rust version](https://img.shields.io/crates/v/staquia?label=crates.io)](https://crates.io/crates/staquia) |
| Python (this one) | [staquia on PyPI](https://pypi.org/project/staquia/) | [![latest Python version](https://img.shields.io/pypi/v/staquia?label=PyPI)](https://pypi.org/project/staquia/) |
| C# | [Staquia on NuGet](https://www.nuget.org/packages/Staquia) | [![latest C# version](https://img.shields.io/nuget/v/Staquia?label=NuGet)](https://www.nuget.org/packages/Staquia) |
| Java | [io.github.nona9614:staquia on Maven Central](https://central.sonatype.com/artifact/io.github.nona9614/staquia) | [![latest Java version](https://img.shields.io/maven-metadata/v?metadataUrl=https%3A%2F%2Frepo1.maven.org%2Fmaven2%2Fio%2Fgithub%2Fnona9614%2Fstaquia%2Fmaven-metadata.xml&label=Maven%20Central)](https://central.sonatype.com/artifact/io.github.nona9614/staquia) |
| Swift | [staquia-swift (Swift Package Manager)](https://github.com/Nona9614/staquia-swift) | [![latest Swift version](https://img.shields.io/github/v/tag/Nona9614/staquia-swift?sort=semver&label=tag)](https://github.com/Nona9614/staquia-swift) |
| Go | [github.com/Nona9614/staquia-go](https://pkg.go.dev/github.com/Nona9614/staquia-go) | [![latest Go version](https://img.shields.io/github/v/tag/Nona9614/staquia-go?sort=semver&label=tag)](https://pkg.go.dev/github.com/Nona9614/staquia-go) |
<!-- stq:end libraries -->

- [Install](#install)
- [Quick start](#quick-start)
- [How positions work](#how-positions-work)
- [Creating a system](#creating-a-system) (and [presets](#presets))
- [Positions](#positions)
- [Results and errors](#results-and-errors)
- [Lexical list](#lexical-list)
- [Storing positions in a database](#storing-positions-in-a-database)
- [Concurrent edits (noise)](#concurrent-edits-noise)
- [Differences with JavaScript](#differences-with-javascript)
- [Running the tests](#running-the-tests)
- [License](#license)

## Install

```bash
pip install staquia
```

Or `uv add staquia`, `poetry add staquia`... The package has no dependencies and needs Python 3.10 or later.

## Quick start

Any object with an `id` and a `position` attribute works: a Django or SQLAlchemy model, a dataclass, a pydantic model. `mypy --strict` and pyright accept them all as `LexicalList[Task]`, SQLAlchemy's `Mapped[str]` columns included.

```pycon
>>> from dataclasses import dataclass
>>> from staquia import Err, LexicalList, Ok, Staquia

>>> @dataclass
... class Task:
...     id: int
...     title: str
...     position: str = ""

>>> tasks: LexicalList[Task] = LexicalList(Staquia.alphabet())

>>> # Every operation returns a Result: an Ok with the value, or an Err with what failed
>>> for task in (Task(1, "Write"), Task(2, "Review"), Task(3, "Publish")):
...     added = tasks.append(task)  # "mmmmm", "mmmmn" and "mmmmo", each with a random digit (the low noise)
...     if isinstance(added, Err):
...         print(added.error)  # for example a repeated id

>>> # Moves "Publish" between "Write" and "Review": only its position changes, save this one row
>>> match tasks.move(3, after=1, before=2):
...     case Ok(moved):
...         print(moved.value.title, "is the only row to save")
...     case Err(error):
...         print(error)  # for example a gap with no room left
Publish is the only row to save
>>> [task.value.title for task in tasks]
['Write', 'Publish', 'Review']

```

## How positions work

A system has a zero character and a range of characters from `first` to `last`: they are the digits of a number system of base `(last - first) + 2`. A position is a number written with those digits, split in two sections:

- `N`, of a fixed length `ln`: stacking an item before or after the list adds or subtracts `1` here, so positions never get longer.
- `Z`, of up to `lz` digits: moving an item between two adjacent positions takes the middle value here, one digit longer.

Positions compare exactly as their strings, so a database sorts them with a plain `ORDER BY position`. Moving items again and again into the same gap makes positions grow: the system warns at the **threshold** length and fails at the **overflow** length, and the list can then be repaired around that item (`repair`, only the positions near it spaced again) or rebalanced (every position spaced again).

## Creating a system

```pycon
>>> from staquia import Staquia

>>> # The alphabet: "!" is 0, "a" is 1 and "z" is 26, a base 27 system
>>> alphabet = Staquia.create("!", "a", "z", 5, 15, 0.15)
>>> alphabet.base, alphabet.max_length, alphabet.threshold_length
(27, 20, 17)

>>> # The default system: "!", from "°" (U+00B0) to "ұ" (U+04B1), base 1027,
>>> # ln = 5, lz = 20, threshold 0.15, low noise
>>> system = Staquia.default()

>>> # Every preset takes keyword overrides
>>> longer = Staquia.default(ln=6, noise="off")

```

`create(zero, first, last, ln, lz, threshold, *, noise="off")` checks the configuration once and raises `CreateError` (a `ValueError`) when:

- the characters are not `zero < first <= last`, or are not single characters,
- a character is above `U+FFFF`, or the range includes the surrogates (`U+D800` to `U+DFFF`), so Python, JavaScript, Rust, UTF-8 and UTF-16 compare them in the same order,
- `ln` or `lz` is `0`, or `ln + lz` is above 32,
- the threshold factor is not from `0` to `1`,
- the noise is not `"off"`, `"low"` or `"high"`, or doesn't leave 2 digits of `lz` for the order.

The same rules and messages as the JavaScript and Rust libraries. The presets without arguments never raise it.

### Presets

Ready to use systems, no parameters to choose. Change any of them with keyword arguments: `Staquia.url_safe(ln=6, noise="high")`.

| Preset | Characters | Base | Start | Pick it when |
| --- | --- | --- | --- | --- |
| `Staquia.ascii()` | `!` + printable ASCII from `#` to `~` without `'`, `\` and `` ` `` | 90 | `PPPPP!` | you want plain ASCII: the most compact per byte, nothing to escape in JSON, SQL or logs |
| `Staquia.url_safe()` | `-`, `0`-`9`, `A`-`Z`, `_`, `a`-`z` | 64 | `VVVVV-` | positions go in URLs, file names or HTML ids |
| `Staquia.base36()` | `0`-`9`, `a`-`z` | 36 | `iiiii0` | the column is case insensitive (MySQL's default) or keys must be alphanumeric |
| `Staquia.alphabet()` | `!` + `a`-`z` | 27 | `mmmmm!` | you want to read them in logs and docs (every example here uses it) |
| `Staquia.default()` | `!` + `°` to `ұ` | 1027 | `ʰʰʰʰʰ!` | the shortest in characters (PostgreSQL `varchar(n)` counts characters) |

Every preset has `ln = 5`, `lz = 20` (positions up to 25 characters, a `varchar(25)` column), a threshold of `0.15` and low noise. The characters of `url_safe` are the ones of URL safe base64, but sorted by their code instead of the base64 order: positions are sort keys, not encoded data, so they keep the order a database compares them in.

Any other set of characters works too, not only a range: `Staquia.from_characters(characters, ln, lz, threshold)` takes the zero followed by every digit, sorted by their code.

```pycon
>>> # The digits without the vowels: "0" is the zero, base 22
>>> system = Staquia.from_characters("0bcdfghjklmnpqrstvwxyz", 5, 15, 0.15)
>>> start = system.start()
>>> if start.ok:
...     print(start.value)
nnnnn0

```

## Positions

```pycon
>>> system = Staquia.create("!", "a", "z", 5, 15, 0.15)

>>> # Every function returns a Result: match it to get the position, or what failed
>>> match system.start():  # the middle digit, as much room before as after
...     case Ok(start):
...         print(start)
...     case Err(error):
...         print(error)
mmmmm!

>>> match system.next(start), system.previous(start):
...     case Ok(after), Ok(before):
...         print(after, before)
mmmmn! mmmml!

>>> match system.core(start, after):  # between both, in either order
...     case Ok(core):
...         print(core)
mmmmmn

>>> # From a stored string; shorter strings are completed with zeroes to the right
>>> forged = system.forge("xy")
>>> if forged.ok:
...     print(forged.value)
xy!!!!

>>> # Positions compare, sort and hash with the same order as their strings
>>> before < start < core < after
True

```

A `Position` is an immutable value: its digits and the signature of the system that created it (its characters and `ln`), with no reference to the system, so it can be compared, hashed, copied and pickled freely. `str(position)` is the value to store and `len(position)` its length. A position never equals a string (`position == "mmmmm"` is just `False`): compare `str(position) == "mmmmm"`. `position.n`, `position.z` and `position.digits` give its digits, and `system.from_digits(digits)` creates a position back from them.

## Results and errors

Every operation that can fail returns a `Result`: an `Ok` with its `value`, or an `Err` with its `error`. Check it with `match` or `isinstance(result, Err)`, and handle the error: it tells what failed and how to fix it. `result.ok` works too, but only mypy narrows `if result.ok:` to the `Ok` (pyright and Pylance narrow `match`, `isinstance` and `result.ok is True`). `unwrap()` returns the value or raises the error, without saying why it was not expected: keep it as a last resort, for scripts and tests.

```pycon
>>> from staquia import Err, InvalidCharacterError, Ok, ThresholdReachedError

>>> match system.forge("abC"):
...     case Ok(position):
...         print("valid", position)
...     case Err(InvalidCharacterError(string, index)):
...         print("not a digit at", index)
not a digit at 2

>>> # A threshold warning still has a valid position: use it, and repair the list soon
>>> match system.forge("m" * 17):
...     case Ok(position) | Err(ThresholdReachedError(position)):
...         print(position)
mmmmmmmmmmmmmmmmm

```

Errors are returned, not raised, because some of them are warnings with a valid position inside. They are still exceptions (`StaquiaError` is the base of them all), so `except StaquiaError` catches them when you raise one, and they can be pickled across processes (Celery, multiprocessing).

| Error | When |
| --- | --- |
| `InvalidCharacterError` | `forge` found a character that is not a digit of the system (`index`, `character`) |
| `SystemOverflowError` | the position would be longer than `ln + lz` (`length`, `limit`), or `next` of the last value of `N` / `previous` of the first one (`direction`) |
| `ThresholdReachedError` | the position reached the threshold: it is still valid (`position`) but the list should be repaired |
| `CollisionRiskError` | the random digits of the noise didn't fit whole: the position is valid (`position`) but more likely to collide |
| `SystemMismatchError` | the position was created by a system with another configuration |
| `LexicalError` | an operation of a list failed: its `kind` tells why, `id` is the item and `__cause__` the position error behind it |
| `CreateError` | raised by `create` and `from_characters` for an invalid configuration |

The position errors share the base `PositionError`, with the `position` they are about.

For what `match` says at length, `Ok` and `Err` share the helpers of Rust's `Result`. Each runs on its own side and returns the other one as it is, so they need no check first, and mypy and pyright keep both types through a chain:

| Helper | On an `Ok` | On an `Err` |
| --- | --- | --- |
| `map(fn)` | changes the value | returns the same error |
| `map_err(fn)` | returns the same value | changes the error, like into one of your app |
| `and_then(fn)` | calls the next operation that can fail | returns the same error, `fn` is not called |
| `or_else(fn)` | returns the same value | recovers with an operation that can fail |
| `unwrap_or(default)`, `unwrap_or_else(fn)` | the value | the fallback, without raising |
| `is_ok_and(fn)`, `is_err_and(fn)` | `fn(value)`, `False` | `False`, `fn(error)` |
| `inspect(fn)`, `inspect_err(fn)` | calls `fn` with the value | calls `fn` with the error |

```pycon
>>> from staquia import SystemOverflowError

>>> system.start().and_then(system.next).map(str).unwrap_or("none")  # stops at the first error
'mmmmn!'
>>> last = system.forge("zzzzz").unwrap()
>>> system.next(last).is_err_and(lambda error: isinstance(error, SystemOverflowError))
True

```

## Lexical list

`LexicalList` keeps the order of your values and their positions in sync, as a doubly linked list of ids. It reads the `id` of your objects and writes every new position string into their `position` attribute.

| Method | |
| --- | --- |
| `append(value)` / `appendleft(value)` | adds at the end / start |
| `move(id, after=, before=)` | moves between two neighbors (only `after` for the end, only `before` for the start), only the moved item changes |
| `remove(id)` | removes the item and gives its value back |
| `set(values)` | loads rows already sorted by position (any iterable, like a QuerySet), verified and not changed |
| `set(values, untrusted=True)` | loads rows and repairs them: sorted, duplicates and invalid positions given new ones |
| `sort(key=, reverse=)` | sorts like `list.sort` and spaces every position again from the start |
| `rebalance()` | spaces every position again keeping the order |
| `repair(id, reach=8)` | spaces again only the positions around an item, to retry after its gap is full |
| `head()` / `tail()` | the position a new item would get at the start / end |
| `len(items)`, `for item in items`, `reversed(items)`, `items[i]`, `id in items`, `items.get(id)`, `items.first`, `items.last` | reading, like a Python sequence of `LexicalItem`s: `item.value` is your object |
| `items.selected = id` | the selected item, cleared when it is removed |

When an operation fails, neither the list nor your values are changed. The operations return the items to save: `append`, `appendleft` and `move` the item, `set` the affected items and the list, `sort` and `rebalance` the affected items and every item, and `repair` the affected items.

`rebalance` changes almost every position of the list. When a `move` fails because its gap is full, `repair` is enough: the item and `reach` items on each side of it get new positions spread evenly between the two items around them, which don't change.

```pycon
>>> tasks = LexicalList(Staquia.create("!", "a", "z", 5, 15, 0.15))
>>> for task_id in range(1, 41):
...     added = tasks.append(Task(task_id, f"Task {task_id}"))
...     if not added.ok:
...         print(added.error)

>>> # Moves new tasks again and again into the same gap, until it is full
>>> after = 10
>>> for task_id in range(41, 300):
...     added = tasks.append(Task(task_id, "New"))
...     if not added.ok:
...         print(added.error)
...         break
...     moved = tasks.move(task_id, after=after, before=11)
...     if not moved.ok:
...         break
...     after = task_id

>>> moved.error.kind
<LexicalErrorKind.POSITION: 'position'>
>>> match tasks.repair(after):
...     case Ok(repaired):
...         print(len(repaired) <= 17)  # the rows to save, in one transaction
...     case Err(error):
...         print(error)
True
>>> tasks.move(task_id, after=after, before=11).ok
True

```

`repair` takes any item next to the full gap: the item before it, or the one after it when the move goes to the top and there is no item before it (`tasks.repair(after if after is not None else before)`).

The new positions are as short as possible, at most two digits longer than `N`. When the items don't fit in that length the reach is doubled and it tries again; a window that reaches an end of the list stacks its positions from the other side, and one that covers the whole list is a `rebalance`.

## Storing positions in a database

<!-- stq:begin database -->
Store the position in a text column and always read the rows `ORDER BY position`. The database **must compare the positions byte by byte** (a binary collation), otherwise its order won't match the library order: many collations ignore symbols like the `!` zero, or the letter case.

| Database   | Binary collation                                            |
| ---------- | ----------------------------------------------------------- |
| PostgreSQL | `COLLATE "C"` or `COLLATE "POSIX"`                          |
| MySQL      | `utf8mb4_bin`                                               |
| SQL Server | `Latin1_General_100_BIN2_UTF8` (or any `_BIN2` collation)   |
| SQLite     | `BINARY` (the default)                                      |
| MongoDB    | The default string comparison, without a `collation` option |

```sql
-- PostgreSQL
CREATE TABLE tasks (
  id       serial PRIMARY KEY,
  list_id  integer NOT NULL,
  title    text NOT NULL,
  position varchar(25) COLLATE "C" NOT NULL,
  -- One position per list, checked at the end of the transaction
  CONSTRAINT tasks_position UNIQUE (list_id, position) DEFERRABLE INITIALLY DEFERRED
);
```

`varchar(25)` holds every position of the presets. Check the collation once when you create the table: `SELECT collation_name FROM information_schema.columns WHERE table_name = 'tasks' AND column_name = 'position'` must name a binary collation (empty means the database default, which is rarely binary). A wrong collation fails late, at the first position with a `!`: loading the rows returns a `"not-ordered"` error that shows both positions. `untrusted=True` would hide it and rewrite positions on every load, so fix the collation instead.

Only PostgreSQL can defer the unique check to the end of the transaction. SQLite (drop `COLLATE` and `DEFERRABLE`, keep a plain `UNIQUE (list_id, position)`), MySQL and SQL Server check it row by row or statement by statement, so a `repair` or `rebalance` saved row by row can fail: a new position may still belong to a row saved a moment later. Save those rows in two steps in the same transaction: first `UPDATE tasks SET position = CONCAT(' ', id) WHERE id IN (...)` (on SQLite write `' ' || id`: `CONCAT` only exists since SQLite 3.44), then the new positions.

Two users who move items into the same gap at the same time can get the same position (noise makes it rare). The unique constraint rejects the second write: roll back, read the rows again and repeat the move with the new neighbors.

Read the rows `ORDER BY position` into a list with `set(rows)`, and save only the rows each operation returns. A new row has no id until the `INSERT`, so take its position first, `items.tail()` for the end or `items.head()` for the top, and let the database give the id: `INSERT INTO tasks (list_id, title, position) VALUES (...) RETURNING id`. The [Database chapter](https://nona9614.github.io/staquia/#view=database&lang=python) has the tables for SQLite, MySQL and SQL Server, the ORM recipes and how to migrate an integer order column.
<!-- stq:end database -->

## Concurrent edits (noise)

When two clients move an item into the same gap at the same time, both get the **same** position and the unique constraint of the database rejects one of the writes. With `noise` every new position ends with random digits, so both writes succeed. The default system and the presets have **low** noise; `create` and `from_characters` have none unless you pass it:

```pycon
>>> from staquia import Noise

>>> system = Staquia.default(noise=Noise.HIGH)  # or noise="high"
>>> start = system.start()
>>> if start.ok:
...     print(len(start.value))  # N and two random digits
7

```

| Noise | Random digits | Collision odds of two clients (default system) | Moves into one gap (default system) |
| --- | --- | --- | --- |
| `Noise.OFF` (`create`) | 0 | always the same position | 160 to 176 |
| `Noise.LOW` (presets) | 1 | 1 in 1,026 | about 100 to 158 |
| `Noise.HIGH` | 2 | 1 in about a million | about 98 to 150 |

- The two items keep an arbitrary but **stable** order: the strings never change, so every client and every `ORDER BY` sees the same one.
- Positions still sort as **plain strings**: the random digits never make a position pass its neighbor, and a position never ends with the zero.
- When the random digits don't fit whole a `CollisionRiskError` is returned with the valid position: `repair` the list.
- Only `start`, `next`, `previous` and `core` (and so `append`, `appendleft` and `move`) are noisy. `rebalance`, `sort`, `set` and `repair` stay deterministic.
- `system.deterministic()` turns the noise off until `system.noisy()`.

### The randomizer

The random digits come from **SplitMix64**, the same generator as the JavaScript and Rust libraries. It is not a cryptographic generator and doesn't need to be: positions are not secrets, the noise only has to make two clients draw different digits.

- **One state per thread**, seeded from the operating system (`secrets`), so you never need to seed it.
- **Forked workers take a new seed.** gunicorn, Celery and multiprocessing workers are forks of one process: each child reseeds itself, otherwise every worker would draw the same digits.
- **The same in every language:** `noise_seed(42)` seeds the current thread and gives the same digits on every run, and the same positions as JavaScript's `noiseSeed(42)` and Rust's `noise_seed(42)`, for tests. `noise_seed()` takes a new seed.

```pycon
>>> from staquia import noise_seed

>>> noise_seed(42)
>>> start = Staquia.alphabet().start()
>>> if start.ok:
...     print(start.value)
mmmmmt

```

Never give every client the same seed (a constant or the clock), or they all draw the same digits and collide again.

## Differences with JavaScript

The logic and the positions are the same; the API follows Python conventions:

- Snake case and the names of Python's containers: `append` / `appendleft` instead of `push` / `unshift`, `remove(id)` instead of `delete`, `move(id, after=, before=)`, `sort(key=, reverse=)` instead of a comparator, `items.get(id)` instead of `find`, `items[i]` instead of `at`, iteration instead of `toArray()`, `items.selected = id` instead of `select`.
- Keyword arguments instead of option objects: `Staquia.ascii(noise="high")`, `set(rows, untrusted=True)`, `repair(id, reach=16)`.
- `create` and `from_characters` raise a `CreateError` for an invalid configuration, where JavaScript returns it in a `Result` (with `expect` for the quick path); the presets with keyword arguments too. Every other result is checked with `ok` or `match`.
- `OverflowError` is `SystemOverflowError` (`OverflowError` is a Python built-in), and an edge of `N` is the same error with a `direction`.
- `LexicalError.kind` instead of `type` (a Python built-in), as a string enum: `error.kind == "not-found"` works.
- `Noise` is a string enum: `Noise.HIGH` or `"high"`.
- `len(position)` is the length of the stored string (`"mmmmm!"` is 6); JavaScript's `position.length` is the length measured when the position was created, which doesn't count the zeroes that complete it (5, `position.measured` in Python). The checks use that measured length in every language.
- Ids can be any hashable value but `None`, and the list can't contain a cycle, so there is no map overflow error.

## Running the tests

```bash
uv sync --locked
uv run pytest
uv run ruff check
uv run mypy
```

The tests of the JavaScript library are ported with the same names (`tests/unit/`, `tests/staquia/`, `tests/lists/`, `tests/noise/`), the Python-only behavior is in `tests/test_python_*.py`, and the examples of this README and of the docstrings run as doctests.

`tests/cross_language/` replays the operations recorded in `tests/fixtures/*.tsv` with the JavaScript library: 33,229 positions, 12,712 list operations and 7,334 seeded noisy operations, all identical. To record them again, from the `javascript/` folder of the staquia repository:

```bash
node_modules/.bin/tsx ../rust/tests/fixtures/generate.ts
```

and copy `rust/tests/fixtures/*.tsv` to `python/tests/fixtures/`.

## License

MIT (see `LICENCE`), the same as the JavaScript and Rust libraries.
