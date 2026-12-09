# Staquia (Python) Changelog

Select a version below to view the changelog history:

- [Staquia 0.2.1](#v021) **Current**
- [Staquia 0.2.0](#v020)
- [Staquia 0.1.2](#v012)
- [Staquia 0.1.1](#v011)
- [Staquia 0.1.0](#v010)

## V0.2.1

The same positions as 0.2.0 and the JavaScript library 0.11.0.

- `and_then` and `or_else` accept any result with an `ok` flag (the new `SupportsOk` protocol), like the `Ok` and `Err` classes of an app: mypy and pyright rejected them before, as the function had to return staquia's classes. Like the JavaScript library 0.11.0.

## V0.2.0

The same positions as 0.1.2, the JavaScript library 0.10.0, the Rust crate 0.6.0, the C# library 0.4.0, the Java library 0.3.0, the Swift package 0.2.0 and the Go module 0.1.0.

- `Ok` and `Err` get the helpers of Rust's `Result`: `map`, `map_err`, `and_then`, `or_else`, `unwrap_or`, `unwrap_or_else`, `is_ok_and`, `is_err_and`, `inspect` and `inspect_err`, like the JavaScript library 0.10.0. They are typed for mypy and pyright, which keep the value and error types through a chain.
- Pyright (and so Pylance) reports no errors in the package or the tests: the results are narrowed with `isinstance`, and `PositionError.position` is a read-only property, so `SystemOverflowError.position` and the other subclasses can be a `PositionLike` without `None`. CI runs pyright next to mypy.

## V0.1.2

The same positions as 0.1.1, the JavaScript library 0.9.0, the Rust crate 0.5.0, the C# library 0.3.0, the Java library 0.2.0, the Swift package 0.2.0 and the Go module 0.1.0.

- `mypy --strict` and pyright accept SQLAlchemy 2 models (`Mapped[str]`) and Django fields as list values: the `Item` protocol reads `id` and `position` as read-only properties, and the list writes `position` with `setattr`.
- The list writes a position into a value only when it changes, so a trusted `set` no longer marks every loaded SQLAlchemy object as dirty.
- README: `isinstance(result, Err)` and `match` narrow in pyright and Pylance (`if result.ok:` only in mypy); the quick start annotates `LexicalList[Task]`; the shared database section and package table.
- The not-ordered error of `set` names the two positions as they were received, and tells first to check that the database compares positions byte by byte (Postgres: `COLLATE "C"`): rows read with `ORDER BY position` come out of order with a wrong collation, and `untrusted=True` would hide that. Before, it only suggested `untrusted=True`.
- The README and the API reference show the Staquia icon, as its logo and favicon.
- README: the retry when two users move into the same gap (roll back, read again, move again); a position never equals a string, compare `str(position)`.

## V0.1.1

The same positions as 0.1.0, the JavaScript library 0.8.0 and the Rust crate 0.3.1.

- The documentation handles every result (`match` or `ok` checks) instead of unwrapping it; `unwrap()` is documented as a last resort for scripts and tests.
- An unknown noise (`noise="loud"`) raises a `CreateError` (`The noise must be 'off', 'low' or 'high' (got 'loud').`), like every other invalid configuration, instead of the `ValueError` of the `Noise` enum. `CreateError` is a `ValueError`, so `except ValueError` still catches it. The same check and message as the JavaScript library.

## V0.1.0

The first version: the same positions as the JavaScript library 0.7.0 and the Rust crate 0.3.0.

- **Systems:** `Staquia.create(zero, first, last, ln, lz, threshold, *, noise)`, `Staquia.from_characters(...)` and the presets `default`, `alphabet`, `ascii`, `url_safe` and `base36` (`ln = 5`, `lz = 20`, threshold `0.15`, low noise), each one with keyword overrides. An invalid configuration raises `CreateError`, a `ValueError`.
- **Positions:** `start`, `next`, `previous`, `core`, `forge`, `from_digits`, `spread` and `stack_room`, returning `Ok` / `Err` results that work with `match`; `unwrap()` raises the error. `Position` is an immutable value that compares, hashes and pickles like its string.
- **Errors:** `StaquiaError` and its subclasses, returned in an `Err` and picklable: `InvalidCharacterError`, `SystemOverflowError` (JavaScript's `OverflowError`, with the edges of `N` as a `direction`), `ThresholdReachedError`, `CollisionRiskError`, `SystemMismatchError`, `LexicalError` (with `kind`, `id` and the position error as `__cause__`) and `CreateError`.
- **Noise:** `Noise.OFF`, `LOW` and `HIGH` (also the strings `"off"`, `"low"`, `"high"`), SplitMix64 with `noise_seed`, one state per thread, and a new seed in every forked process (gunicorn, Celery, multiprocessing).
- **LexicalList:** `append`, `appendleft`, `remove`, `move(id, after=, before=)`, `set(rows, untrusted=)`, `sort(key=, reverse=)`, `rebalance` and `repair(id, reach=8)`, for any object with an `id` and a `position` attribute; it reads like a Python sequence (`len`, iteration, `reversed`, indexes, `in`, `get`).
- **Tests:** the JavaScript specs ported with the same names, the cross-language fixtures (33,229 positions, 12,712 list operations, 7,334 seeded noisy operations) replayed identically, and the README and docstring examples as doctests. CI on Python 3.10 to 3.14 with ruff and strict mypy.
